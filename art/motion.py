"""Movements that can be looked up while they are being planned, and written out as CSS."""

from bisect import bisect_right
from collections import Counter

from .letters import number

LINEAR = None
HOLD = "step-end"  # stay, then jump
SMOOTH = (0.37, 0, 0.63, 1)
OUT = (0.2, 0.7, 0.3, 1)  # quick start, soft end
SWING = (0.5, 0, 0.8, 0.5)  # slow start, quick end
BOUNCE = (0.3, 1.7, 0.5, 1)  # goes a little too far and comes back
RISE = (1 / 3, 2 / 3, 2 / 3, 1)  # exactly the first half of a throw into the air
FALL = (1 / 3, 0, 2 / 3, 1 / 3)  # exactly the second half


def _bezier(a, b, u):
    return 3 * a * u * (1 - u) ** 2 + 3 * b * u * u * (1 - u) + u ** 3


def _parameter(ease, part):
    """Where on the easing curve a given part of the time has passed."""
    low, high = 0.0, 1.0
    for _ in range(24):
        middle = (low + high) / 2
        low, high = (middle, high) if _bezier(ease[0], ease[2], middle) < part else (low, middle)
    return (low + high) / 2


class Track:
    """One joint over time: a list of [second, value, easing towards the next value]."""

    def __init__(self, value):
        self.keys = [[0.0, value, LINEAR]]

    def at(self, second):
        i = bisect_right(self.keys, second, key=lambda k: k[0]) - 1
        start, value, ease = self.keys[max(i, 0)]
        if i + 1 >= len(self.keys) or ease == HOLD:
            return value
        end, target, _ = self.keys[i + 1]
        part = (second - start) / (end - start) if end > start else 1.0
        if ease:
            part = _bezier(ease[1], ease[3], _parameter(ease, part))
        if isinstance(value, tuple):
            return tuple(a + (b - a) * part for a, b in zip(value, target))
        return value + (target - value) * part

    def cut(self, second):
        """Forget everything planned after this moment, and stop exactly where it is now."""
        here = self.at(second)
        later = [k for k in self.keys if k[0] > second]
        self.keys = [k for k in self.keys if k[0] <= second]
        last = self.keys[-1]
        if later and isinstance(last[2], tuple) and second > last[0]:
            last[2] = self._first_part(last[2], (second - last[0]) / (later[0][0] - last[0]))
        if second > last[0]:
            self.keys.append([second, here, LINEAR])
        else:
            last[1], last[2] = here, LINEAR

    @staticmethod
    def _first_part(ease, part):
        u = _parameter(ease, part)
        points = [(0, 0), (ease[0], ease[1]), (ease[2], ease[3]), (1, 1)]
        edge = [points[0]]
        while len(points) > 1:
            points = [((1 - u) * a[0] + u * b[0], (1 - u) * a[1] + u * b[1]) for a, b in zip(points, points[1:])]
            edge.append(points[0])
        (x1, y1), (x2, y2), (x3, y3) = edge[1:]
        return (x1 / x3, y1 / y3, x2 / x3, y2 / y3) if abs(x3) > 1e-6 and abs(y3) > 1e-6 else LINEAR

    def move(self, start, *steps):
        """From wherever it is at `start`: each step is (seconds later, value, easing on the way there)."""
        self.cut(start)
        for later, value, *ease in steps:
            self.keys[-1][2] = ease[0] if ease else SMOOTH
            self.keys.append([start + later, value, LINEAR])
        return self

    def mapped(self, change):
        """The same movement with every value changed."""
        other = Track(0)
        other.keys = [[second, change(value), ease] for second, value, ease in self.keys]
        return other

    def css(self, name, form, period, digits=1, sign=1):
        """The keyframes, and the easing they share. `form` is a declaration with {} for each value."""
        kept = [self.keys[0]]
        for key, after in zip(self.keys[1:], [*self.keys[2:], None]):
            if after and self._needless(kept[-1], key, after):
                continue
            kept.append(key)
        usual = Counter(self._timing(ease) for _, _, ease in kept).most_common(1)[0][0]
        frames, before = [], -1
        for second, value, ease in kept:
            before = max(round(100000 * second / period), before + 1)  # two at the same moment would become one
            shown = form.format(*(number(sign * v, digits) for v in (value if isinstance(value, tuple) else (value,))))
            timing = self._timing(ease)
            timing = "" if timing == usual else f";animation-timing-function:{timing}"
            frames.append(f"{number(before / 1000, 3)}%{{{shown}{timing}}}")
        if before < 100000:
            frames.append(f"100%{{{shown}}}")
        return f"@keyframes {name}{{{''.join(frames)}}}", usual

    @staticmethod
    def _timing(ease):
        return "linear" if ease is LINEAR else ease if ease == HOLD else f"cubic-bezier({','.join(number(v) for v in ease)})"

    @staticmethod
    def _needless(before, key, after):
        """Nothing changes here, or it lies on a straight line."""
        if before[1] == key[1] == after[1]:
            return True
        if before[2] is not LINEAR or key[2] is not LINEAR or isinstance(key[1], tuple):
            return False
        part = (key[0] - before[0]) / max(after[0] - before[0], 1e-9)
        return abs(before[1] + (after[1] - before[1]) * part - key[1]) < 0.02
