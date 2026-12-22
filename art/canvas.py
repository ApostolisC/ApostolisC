"""Colours and small helpers shared by the drawings."""

import math
from xml.sax.saxutils import escape

from .letters import number, write

BG, FACE, FACE2 = "#031112", "#041a1b", "#072323"
LINE, LINE2 = "#163636", "#284f4f"
TEAL = ["#14504e", "#0f6661", "#137c75", "#299c92", "#4ec4b4"]  # few to many
INK, INK2, INK3 = "#e6efeb", "#9db3b1", "#6b8785"
BRASS, BRASS2, BRASS3 = "#deb86b", "#a18048", "#5e4929"

MONTHS = ("January February March April May June July August September October November December").split()


def day_month(date):
    return f"{date.day} {MONTHS[date.month - 1]}"


def polar(radius, degrees):
    """A point on the dial. Zero is the index mark at the left, and angles grow clockwise."""
    a = math.radians(degrees)
    return -radius * math.cos(a), -radius * math.sin(a)


def spoke(inner, outer, degrees):
    (x1, y1), (x2, y2) = polar(inner, degrees), polar(outer, degrees)
    return f"M{number(x1)} {number(y1)}L{number(x2)} {number(y2)}"


def arc(radius, start, end):
    (x1, y1), (x2, y2) = polar(radius, start), polar(radius, end)
    return (f"M{number(x1)} {number(y1)}A{number(radius)} {number(radius)} 0 "
            f"{int(end - start > 180)} 1 {number(x2)} {number(y2)}")


def sector(inner, outer, start, end):
    """A ring segment, as a closed shape."""
    (x1, y1), (x2, y2) = polar(inner, end), polar(inner, start)
    return (f"{arc(outer, start, end)}L{number(x1)} {number(y1)}A{number(inner)} {number(inner)} 0 "
            f"{int(end - start > 180)} 0 {number(x2)} {number(y2)}Z")


def text(line, x, baseline, height, colour=INK, weight=None, anchor="start", tracking=0.0, extra=""):
    """A line of engraved text. The stroke is about an eighth of the height of the capitals."""
    weight = weight or max(1.05, height * 0.122)
    return (f'<path class="e" d="{write(line, x, baseline, height, anchor, tracking)}" '
            f'stroke="{colour}" stroke-width="{number(weight)}"{extra}/>')


class Loop:
    """Collects CSS keyframes that share one period, with times written in seconds."""

    def __init__(self, start, period):
        self.start, self.period, self.rules = start, period, []

    def add(self, name, template, points, delay=0.0):
        """points: (second, value) or (second, value, easing towards the next point)."""
        frames = []
        for point in points:
            second, value = point[0], point[1]
            ease = f";animation-timing-function:{point[2]}" if len(point) > 2 else ""
            values = value if isinstance(value, tuple) else (value,)
            frames.append(f"{number(100 * second / self.period, 3)}%{{{template.format(*values)}{ease}}}")
        self.rules.append(f"@keyframes {name}{{{''.join(frames)}}}")
        return self.use(name, delay)

    def use(self, name, delay=0.0):
        return f"{name} {number(self.period)}s linear {number(self.start + delay)}s infinite"

    def css(self):
        return "".join(self.rules)


def document(width, height, title, description, style, defs, body):
    # no rule for prefers-reduced-motion: Windows can report it over Remote Desktop too, and then nothing moved
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" '
        f'role="img" aria-labelledby="t d"><title id="t">{escape(title)}</title><desc id="d">{escape(description)}</desc>'
        f"<style>.e{{fill:none;stroke-linecap:round;stroke-linejoin:round}}{style}</style>"
        f"<defs>{defs}</defs>"
        f'<rect width="{width}" height="{height}" fill="{BG}"/>{body}'
        f'<rect x=".5" y=".5" width="{width - 1}" height="{height - 1}" fill="none" stroke="{LINE}"/></svg>\n')
