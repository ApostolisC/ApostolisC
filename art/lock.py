"""The combination lock.

The dial holds one mark per day of the last year. It turns to three numbers the way a
real lock is opened: one way, back, and one way again. Each stop lines up the gate of
one wheel inside. When all three are in line the fence drops into them, the bolt draws
back, and the counter shows the total.
"""

import math
import random

from .canvas import (BG, BRASS, BRASS2, BRASS3, FACE, FACE2, INK, INK2, INK3, LINE, LINE2, MONTHS, TEAL, Loop, arc,
                     day_month, document, polar, sector, spoke, text)
from .letters import centred, number

FIRST, LAST = "APOSTOLOS", "CHASIOTIS"
TAGLINE = ("I build encrypted software", "that you can host yourself.")

SEAM = 8  # degrees left open between today and a year ago
RIM, RIM_IN, MARK_TOP, MARK_BASE, PINS, KNOB = 218, 206, 200, 146, 122, 63  # radii, from the outside in
WHEELS = ((97, 105), (86, 94), (75, 83))

START = 4.6  # seconds for the opening, before the first round
ROUND = (("rest", 6.5), ("relock", 1.4), ("turn1", 4.8), ("stop1", 4.4), ("turn2", 4.8), ("stop2", 4.4),
         ("turn3", 3.9), ("stop3", 5.6), ("turn4", 3.6), ("unlock", 1.0))
HEAVY = "cubic-bezier(.55,0,.2,1)"  # a turn with some weight behind it
SOFT = "cubic-bezier(.4,0,.3,1)"
SNAP = "cubic-bezier(.5,0,.9,.6)"


class Lock:
    def __init__(self, data, narrow):
        self.data, self.narrow = data, narrow
        self.width, self.height = (390, 776) if narrow else (846, 480)
        self.cx, self.cy, self.scale = (195, 378, 0.8) if narrow else (598, 240, 1)
        self.left = 24 if narrow else 32
        self.cell = (38, 50) if narrow else (37.3, 50)
        self.style, self.defs, self.random = [], [], random.Random(7)

        self.end = {}  # the second at which each part of a round is over
        now = 0.0
        for name, length in ROUND:
            now += length
            self.end[name] = now
        self.loop = Loop(START, now)

        self.days, self.most = data["days"], max(1, data["busiest"][1])
        self.step = (360 - SEAM) / len(self.days)
        self.angle = {date: SEAM / 2 + (i + 0.5) * self.step for i, (date, _) in enumerate(self.days)}
        self.today, first = self.days[-1][0], self.days[0][0]
        self.run, self.run_from, self.run_to = data["streak"]
        self.run_from, self.run_to = self.run_from or self.today, self.run_to or self.today
        self.top_day, self.top_count = data["busiest"]
        self.releases = sorted(r[0] for r in data["releases"] if r[0] >= first)
        self.since = self.releases[0] if self.releases else self.today
        self.stops = [data["total"], self.run, self.top_count, len(self.releases)]

        at = self.angle
        last = self.releases[-1] if self.releases else self.today
        self.turn = self.turns([at[self.today], (at[self.run_from] + at[self.run_to]) / 2, at[self.top_day],
                                (at[self.since] + at[last]) / 2, at[self.today]])

    @staticmethod
    def turns(angles):
        """Rotations that bring each angle to the index: clockwise, back, clockwise, back."""
        here = -angles[0]
        path = [here]
        for i, angle in enumerate(angles[1:]):
            way = 1 if i % 2 == 0 else -1
            move = way * ((way * (-angle - here)) % 360)
            here += move + (360 * way if abs(move) < 50 else 0)  # a small move would not look like a turn
            path.append(here)
        return path

    def reach(self, count):
        """Radius at which the mark for a day ends."""
        return MARK_BASE + (3 + (MARK_TOP - MARK_BASE - 3) * math.sqrt(count / self.most) if count else 1.4)

    def animate(self, selector, template, points, before="", rest=""):
        name = selector.strip(".")
        self.style.append(f"{selector}{{{rest}animation:{before}{self.loop.add(name, template, points)}}}")

    def fade(self, selector, start, stop, ease=0.6):
        """Visible between two moments of the round, hidden at rest."""
        self.animate(selector, "opacity:{}", [(0, 0), (start, 0, "ease-out"), (start + ease, 1), (stop, 1, "ease-in"),
                                              (stop + 0.6, 0), (self.loop.period, 0)], rest="opacity:0;")

    # ---- the dial ---------------------------------------------------------------

    def marks(self):
        """One group of marks per week, so the year can be drawn week by week."""
        active = sorted(c for _, c in self.days if c) or [1]
        edges = [active[int(len(active) * q)] for q in (0.22, 0.45, 0.7, 0.88)]
        weeks = []
        for start in range(0, len(self.days), 7):
            by_colour = {}
            for date, count in self.days[start:start + 7]:
                colour = TEAL[sum(count > e for e in edges)] if count else LINE2
                by_colour.setdefault(colour, []).append(spoke(MARK_BASE, self.reach(count), self.angle[date]))
            lines = "".join(f'<path d="{"".join(paths)}" stroke="{colour}"/>' for colour, paths in by_colour.items())
            weeks.append(f'<g class="w" style="animation-delay:{number(0.15 + 2.5 * start / len(self.days))}s">{lines}</g>')
        self.style.append(".w{animation:grow .9s cubic-bezier(.2,.8,.3,1) backwards}"
                          "@keyframes grow{from{transform:scale(.72);opacity:0}}")
        return f'<g stroke-width="2.05">{"".join(weeks)}</g>'

    def months(self):
        out = []
        firsts = [i for i, (date, _) in enumerate(self.days) if date.day == 1]
        for i in firsts:
            out.append(f'<path d="{spoke(128, MARK_BASE - 2, SEAM / 2 + i * self.step)}" stroke="{LINE2}"/>')
        edges = [0, *firsts, len(self.days)]
        for low, high in zip(edges, edges[1:]):
            if (high - low) * self.step < 14:
                continue
            middle = SEAM / 2 + (low + high) / 2 * self.step
            x, y = polar(134, middle)
            label = text(MONTHS[self.days[low][0].month - 1][:3], 0, 0, 7.6, INK3, 1.05, "middle", 6)
            out.append(f'<g transform="translate({number(x)} {number(y)}) rotate({number(middle - 90)})">{label}</g>')
        return "".join(out)

    def pins(self):
        """A brass dot for every release, stacked when several came out on one day."""
        dots, lit, stacked = [], [], {}
        for i, date in enumerate(self.releases):
            level = min(stacked.get(date, 0), 3)
            stacked[date] = level + 1
            x, y = polar(PINS - 4.7 * level, self.angle[date])
            place = f'cx="{number(x)}" cy="{number(y)}" r="1.75"'
            dots.append(f"<circle {place}/>")
            lit.append(f'<circle {place} style="animation-delay:{number(START + i * 2.6 / len(self.releases))}s"/>')
        lights = self.loop.add("lit", "opacity:{}", [
            (0, 0), (self.end["turn3"] - 0.6, 0, "ease-out"), (self.end["turn3"] - 0.1, 1),
            (self.end["stop3"] - 2.8, 1, "ease-in"), (self.end["stop3"] - 2.2, 0), (self.loop.period, 0)])
        self.style.append(f".lit circle{{opacity:0;animation:{lights}}}")
        return f'<g fill="{BRASS2}">{"".join(dots)}</g><g class="lit" fill="#ffe2a4">{"".join(lit)}</g>'

    def knob(self):
        points = [polar(38 + 13.5 * math.sin(math.radians(6 * a)), a) for a in (2.5 * i for i in range(144))]
        curve = "L".join(f"{number(x, 1)} {number(y, 1)}" for x, y in points)
        self.defs.append(f'<path id="curve" d="M{curve}Z"/><g id="rose">'
                         + "".join(f'<use href="#curve" transform="rotate({i * 10})"/>' for i in range(6)) + "</g>")
        knurls = "".join(spoke(56, KNOB - 1.5, i * 5) for i in range(72))
        return (f'<circle r="{KNOB}" fill="{FACE2}" stroke="{LINE2}"/><path d="{knurls}" stroke="{LINE2}" stroke-width="1.6"/>'
                f'<circle r="54" fill="{FACE}" stroke="{LINE2}"/><g fill="none" stroke="{TEAL[1]}" stroke-width=".55">'
                f'<use href="#rose"/><g class="rose"><use href="#rose" transform="rotate(5)"/></g></g>'
                f'<circle r="22.5" fill="{FACE}" stroke="{TEAL[1]}"/>'
                f'<path d="{spoke(24.5, 53, 0)}" stroke="{BRASS2}" stroke-width="1.6"/>'
                f'<g transform="rotate({number(-self.turn[0])})">'
                + text(FIRST[0] + LAST[0], 0, 6.4, 12.8, BRASS, 1.7, "middle", 4) + "</g>")

    def dial(self):
        end, turn = self.end, self.turn
        points = [(0, turn[0]), (end["relock"] - 0.2, turn[0], HEAVY)]
        for i, stop in enumerate(("stop1", "stop2", "stop3", "unlock"), 1):
            over = 1.3 if turn[i] > turn[i - 1] else -1.3  # run slightly past, then settle
            points += [(end[f"turn{i}"] - 0.45, turn[i] + over, SOFT), (end[f"turn{i}"], turn[i]), (end[stop], turn[i], HEAVY)]
        self.animate(".dial", "transform:rotate({:.2f}deg)", points, rest=f"transform:rotate({number(turn[0])}deg);")
        # One layer of the rosette moves at a ninth of the speed, so the pattern shifts while the dial turns.
        self.animate(".rose", "transform:rotate({:.2f}deg)", [(at, (turn[0] - angle) / 9, *ease) for at, angle, *ease in points])
        for i in (1, 2, 3):
            self.fade(f".on{i}", end[f"turn{i}"] - 0.7, end[f"stop{i}"])

        at, half = self.angle, self.step / 2
        streak = "".join(spoke(MARK_BASE, self.reach(count), at[day]) for day, count in self.days
                         if count and self.run_from <= day <= self.run_to)
        peak = self.reach(self.top_count)
        x, y = polar(peak + 0.4, at[self.top_day])
        return (f'<g class="dial"><circle r="{MARK_BASE - 2}" fill="none" stroke="{LINE2}"/>'
                f'<circle r="127" fill="none" stroke="{LINE}"/>{self.marks()}{self.months()}{self.pins()}'
                f'<g class="on1" fill="none" stroke="{BRASS}" stroke-width="2.05"><path d="{streak}"/>'
                f'<path d="{arc(MARK_BASE - 2, at[self.run_from] - half, at[self.run_to] + half)}"/></g>'
                f'<g class="on2" stroke="{BRASS}"><path d="{spoke(MARK_BASE - 2, peak, at[self.top_day])}" stroke-width="2.4"/>'
                f'<circle cx="{number(x)}" cy="{number(y)}" r="4.2" fill="{BG}" stroke-width="1.6"/></g>{self.knob()}</g>')

    def lens(self):
        """Lights up whichever day is under the index."""
        every = "".join(spoke(MARK_BASE, self.reach(count), self.angle[day]) for day, count in self.days if count)
        self.defs.append(f'<clipPath id="lens"><path d="{sector(MARK_BASE - 1, RIM_IN, -1.3, 1.3)}"/></clipPath>')
        return f'<g clip-path="url(#lens)"><g class="dial"><path d="{every}" stroke="{BRASS}" stroke-width="2.05"/></g></g>'

    # ---- what the dial drives -----------------------------------------------------

    def wheels(self):
        """Each wheel follows the dial until its own gate is in line, then stays there."""
        end = self.end
        first, second, third = (b - a for a, b in zip(self.turn, self.turn[1:4]))

        def misaligned(offset):
            return abs((offset + 180) % 360 - 180) > 25

        back = next((s for s in (0.68, 0.55, 0.8, 0.4) if misaligned(s * -second - first)), 0.68) * -second
        on = next((s for s in (0.8, 0.65, 0.9, 0.5) if misaligned(back - s * third - first)), 0.8) * third
        journeys = [[-first, 0], [back - first, back, 0], [back - on - first, back - on, -on, 0]]
        begins = [end["relock"] - 0.2, end["stop1"], end["stop2"]]

        out = []
        for n, ((inner, outer), journey) in enumerate(zip(WHEELS, journeys)):
            points = [(0, 0), (end["rest"] + 0.35, 0, SOFT), (end["relock"] - 0.25, journey[0])]
            for i, value in enumerate(journey[1:]):
                done = end[f"turn{i + 1}"]
                points += [(begins[i], journey[i], HEAVY), (done - 0.45, value + (1.3 if i % 2 == 0 else -1.3), SOFT), (done, value)]
            points.append((self.loop.period, 0))
            self.animate(f".wheel{n}", "transform:rotate({:.2f}deg)", points, f"spin{n} {number(2.5 + 0.45 * n)}s {HEAVY} .25s backwards,")
            self.style.append(f"@keyframes spin{n}{{from{{transform:rotate({(-150, 205, -290)[n]}deg)}}}}")
            gate = math.degrees(11 / ((inner + outer) / 2))
            count = (40, 24, 60)[n]
            notches = "".join(spoke(inner + 2.6, outer - 2.6, a) for a in (360 * k / count for k in range(count)) if gate < a < 360 - gate)
            out.append(f'<g class="wheel{n}" stroke="{TEAL[1]}"><path d="{sector(inner, outer, gate / 2, 360 - gate / 2)}" '
                       f'fill="{("#0c3837", "#0a3030", "#092a2a")[n]}" stroke-width=".8"/><path d="{notches}" stroke-width="1.2"/></g>')
        return "".join(out)

    def fence(self):
        end = self.end
        self.animate(".fence", "transform:translateX({}px)",
                     [(0, 0), (end["rest"], 0, SOFT), (end["rest"] + 0.45, -33), (end["turn4"] + 0.05, -33, SNAP),
                      (end["turn4"] + 0.35, 0), (self.loop.period, 0)], f"drop .3s {SNAP} 3.65s backwards,")
        self.style.append("@keyframes drop{from{transform:translateX(-33px)}}")
        return (f'<g class="fence"><rect x="-106" y="-2.6" width="32" height="5.2" fill="{BRASS}"/>'
                f'<path d="M-103 0H-77" stroke="{BRASS3}"/></g>')

    def bolt(self):
        """Slides into a slot at the edge of the panel while the lock is closed."""
        end, edge = self.end, (self.width - self.cx) / self.scale
        throw = number(edge - 227)
        self.animate(".bolt", "transform:translateX({}px)",
                     [(0, 0), (end["rest"] + 0.15, 0, SOFT), (end["rest"] + 0.85, throw), (end["turn4"] + 0.4, throw, HEAVY),
                      (self.loop.period - 0.05, 0), (self.loop.period, 0)], f"draw .6s {HEAVY} 3.95s backwards,")
        self.style.append(f"@keyframes draw{{from{{transform:translateX({throw}px)}}}}")
        slot = "".join(f'<rect x="{number(edge - 10)}" y="{y}" width="11" height="19" fill="{FACE2}" stroke="{LINE2}"/>' for y in (-47, 28))
        return (f'{slot}<g class="bolt" stroke="{TEAL[1]}"><rect x="190" y="-25" width="37" height="50" fill="#0c3837"/>'
                f'<path d="M190 -12.5H227M190 0H227M190 12.5H227" stroke-width=".8"/>'
                f'<path d="M224.5 -25V25" stroke="{BRASS2}" stroke-width="1.6"/></g>')

    def lock(self):
        self.defs.append(f'<radialGradient id="face"><stop stop-color="{FACE2}"/><stop offset=".66" stop-color="{FACE}"/>'
                         '<stop offset="1" stop-color="#031415"/></radialGradient>')
        guides = "".join(f'<circle r="{number(self.reach(n))}"/>' for n in (10, 50, 150, 300) if n < self.most)
        graduation = "".join(spoke(RIM_IN + (3 if i % 5 else 0.5), RIM - 3, i * 3.6) for i in range(1, 100))
        # a reflection that stays still while the metal turns under it: faint wedges, stacked
        light = "".join(f'<path d="{sector(0.01, RIM_IN, side + 3.3 * k, side + 92 - 3.3 * k)}"/>' for side in (6, 186) for k in range(13))
        return (f'<g transform="translate({self.cx} {self.cy}) scale({self.scale})">{self.bolt()}'
                f'<circle r="{RIM}" fill="{FACE2}" stroke="{LINE2}"/><path d="{graduation}" stroke="{LINE2}"/>'
                f'<circle r="{RIM_IN}" fill="url(#face)" stroke="{LINE2}"/><g fill="none" stroke="#0a2a2a">{guides}</g>'
                f'{self.dial()}{self.lens()}{self.wheels()}{self.fence()}<g fill="#d8fff4" fill-opacity=".0065">{light}</g>'
                f'<path d="M{-RIM - 1} -7.5L{-RIM_IN + 6} 0L{-RIM - 1} 7.5Z" fill="{BRASS}"/></g>')

    # ---- the name and the counter ---------------------------------------------------

    def drums(self, name, x, y, strips, colour):
        """A row of wheels seen from the side. `strips` holds (markup, rows to spin on opening, seconds, delay)."""
        w, h = self.cell
        wide = number(len(strips) * w - 2)
        self.defs.append(f'<clipPath id="{name}"><rect x="{x}" y="{y}" width="{wide}" height="{h}"/></clipPath>')
        faces = "".join(f'<rect x="{number(x + i * w)}" y="{y}" width="{number(w - 2)}" height="{h}" '
                        f'fill="url(#drum)"/>' for i in range(len(strips)))
        reels = "".join(f'<g transform="translate({number(x + (i + 0.5) * w - 1)} {number(y + h / 2)})">'
                        f'<g class="reel" style="--s:{number(rows * h)}px;'
                        f'animation-duration:{number(seconds)}s;animation-delay:{delay}s">{markup}</g></g>'
                        for i, (markup, rows, seconds, delay) in enumerate(strips))
        return (f'{faces}<g clip-path="url(#{name})"><g class="e" stroke="{colour}" stroke-width="3.3">{reels}</g></g>'
                f'<rect x="{x}" y="{y}" width="{wide}" height="{h}" fill="url(#edge)"/>')

    def name(self):
        alphabet = "ABCDEFGHIKLMNOPRSTUVXYZ"
        self.defs.append(
            f'<linearGradient id="drum" x2="0" y2="1"><stop stop-color="{BG}"/><stop offset=".5" stop-color="#0b2e2f"/>'
            f'<stop offset="1" stop-color="{BG}"/></linearGradient>'
            f'<linearGradient id="edge" x2="0" y2="1"><stop stop-color="{BG}"/><stop offset=".3" stop-color="{BG}" stop-opacity="0"/>'
            f'<stop offset=".7" stop-color="{BG}" stop-opacity="0"/><stop offset="1" stop-color="{BG}"/></linearGradient>'
            + "".join(f'<path id="{c}" d="{centred(c, 0, 0, 27)}"/>' for c in alphabet))
        self.style.append(".reel{animation:reel 2.4s cubic-bezier(.12,.7,.25,1.012) backwards}@keyframes reel{from{transform:translateY(var(--s))}}")
        rows = []
        for r, word in enumerate((FIRST, LAST)):
            strips = []
            for i, letter in enumerate(word):
                spins = 9 + (5 * i + 3 * r) % 6 + i // 2
                cells = [(0, letter)] + [(-k, self.random.choice(alphabet)) for k in range(1, spins + 1)]
                markup = "".join(f'<use href="#{c}" y="{row * self.cell[1]}"/>' for row, c in cells)
                strips.append((markup, spins, 2.1 + 0.11 * i + 0.25 * r, 0.2))
            rows.append(self.drums(f"row{r}", self.left, 24 + r * (self.cell[1] + 2), strips, INK))
        return "".join(rows) + "".join(text(line, self.left, y, 11.5, INK2) for line, y in zip(TAGLINE, (157, 178)))

    def counter(self):
        end, high = self.end, self.cell[1]
        x, y = self.left, 582 if self.narrow else 264
        self.defs.append("".join(f'<path id="n{d}" d="{centred(str(d), 0, 0, 28)}"/>' for d in range(10)))
        size = max(len(str(s)) for s in self.stops)
        rolls = [(end["relock"], end["turn1"]), (end["stop1"], end["turn2"]), (end["stop2"], end["turn3"]), (end["stop3"], end["turn4"])]
        strips = []
        for i in range(size):
            row, rests, cells = 0, [0], []
            for s, value in enumerate([*self.stops, self.stops[0]]):
                if s:  # some digits to pass on the way, more of them on the faster wheels
                    cells += [(row + k, self.random.randrange(10), "") for k in range(1, 4 + 2 * i)]
                    row += 4 + 2 * i
                    rests.append(row)
                leading = i < size - len(str(value))
                cells.append((row, str(value).rjust(size, "0")[i], ' opacity=".2"' if leading else ""))
            opening = 8 + 3 * i
            cells += [(-k, self.random.randrange(10), "") for k in range(1, opening + 1)]
            points = [(0, 0)]
            for (start, stop), a, b in zip(rolls, rests, rests[1:]):
                points += [(start + 0.3, -a * high, HEAVY), (stop - 0.35 + 0.1 * i, -b * high)]
            points.append((self.loop.period, -rests[-1] * high))
            self.animate(f".digit{i}", "transform:translateY({}px)", points)
            markup = "".join(f'<use href="#n{d}" y="{r * high}"{faint}/>' for r, d, faint in cells)
            strips.append((f'<g class="digit{i}">{markup}</g>', opening, 2.5 + 0.25 * i, 0.6))
        return self.drums("count", x, y, strips, BRASS) + self.captions(x + size * self.cell[0] + 14, y)

    def captions(self, x, y):
        end = self.end
        run = f"since {day_month(self.run_from)}" if self.run_to == self.today else f"until {day_month(self.run_to)}"
        lines = [("contributions", "in the last year"), ("days in a row,", run), ("contributions", f"on {day_month(self.top_day)}"),
                 ("DockVault releases", f"since {day_month(self.since)}")]
        self.animate(".say0", "opacity:{}", [(0, 1), (end["rest"] + 0.9, 1, "ease-in"), (end["rest"] + 1.3, 0), (end["turn4"] - 0.5, 0, "ease-out"),
                                             (end["turn4"], 1), (self.loop.period, 1)])
        for i in (1, 2, 3):
            self.fade(f".say{i}", end[f"turn{i}"] - 0.4, end[f"stop{i}"] - 0.2, 0.5)
        return "".join(f'<g class="say{i}">{text(a, x, y + 21, 11.5, INK)}{text(b, x, y + 41, 11.5, INK2)}</g>' for i, (a, b) in enumerate(lines))

    def combination(self):
        """The three numbers, each with the sign used for it on the dial."""
        x, y = self.left, 672 if self.narrow else 356
        out = [text("Combination", x, y, 9.5, INK3)]
        for i, (value, label) in enumerate(zip(self.stops[1:], ("days in a row", "on the busiest day", "DockVault releases"))):
            base = y + 28 + 25 * i
            sign = ("".join(f'<path d="M{x + 1 + 4 * k} {base}v-{tall}"/>' for k, tall in enumerate((5, 9, 7, 10, 6))),
                    f'<path d="M{x + 9} {base}v-11"/>',
                    f'<circle cx="{x + 9}" cy="{base - 5}" r="2.6" stroke="none"/>')[i]

            def row(ink, note, metal):
                return (f'<g stroke="{metal}" fill="{metal}" stroke-width="2">{sign}</g>'
                        + text(str(value), x + 66, base, 11.5, ink, anchor="end") + text(label, x + 78, base, 11.5, note))
            out.append(f'{row(INK2, INK3, BRASS2)}<g class="on{i + 1}">{row(INK, INK, BRASS)}</g>')
        return "".join(out)

    def drawing(self):
        body = self.lock() + self.name() + self.counter() + self.combination()
        if not self.narrow:
            self.style.append(".rule{stroke-dasharray:1 1;animation:rule 1.1s cubic-bezier(.6,0,.2,1) 2.7s backwards}@keyframes rule{from{stroke-dashoffset:1}}")
            body += f'<path class="rule" pathLength="1" d="M{self.left} {self.cy}H{self.cx - RIM}" stroke="{BRASS}" stroke-width="1.2"/>'
        description = (f"A combination lock drawn from GitHub activity, one mark per day. {self.data['total']:,} contributions in the last year. "
                       f"Longest run: {self.run} days. Busiest day: {day_month(self.top_day)}, with {self.top_count}. "
                       f"{len(self.releases)} DockVault releases since {day_month(self.since)}.")
        return document(self.width, self.height, f"{FIRST.title()} {LAST.title()}", description,
                        "".join(self.style) + self.loop.css(), "".join(self.defs), body)


def draw(data, narrow=False):
    return Lock(data, narrow).drawing()
