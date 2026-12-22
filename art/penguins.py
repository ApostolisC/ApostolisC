"""The snowball fight from fight.py, drawn: two penguins, a chick that watches, and falling snow."""

import math
import random

from . import christmas, figures
from .canvas import BG, BRASS, INK, LINE2, TEAL, document, text
from .fight import CARRY, GRAVITY, HAND, LIVES, REST, SHOULDER, series
from .figures import CORAL, FOOT, ORANGE, ORANGE2, SHADOW, SNOWY
from .letters import number
from .motion import BOUNCE, FALL, HOLD, LINEAR, OUT, RISE, SMOOTH, Track

NAMES = ("Derek", "Pip")
SNOW, SNOW2, SNOW3 = "#3d7f7c", "#1b4e4e", "#6fb3ad"
AWAY = -60  # where a snowball waits while nobody is throwing it

HEART = "M0 7C-10 .5 -9 -7 -4.4 -7C-2 -7 -.5 -5.6 0 -4C.5 -5.6 2 -7 4.4 -7C9 -7 10 .5 0 7Z"


def dots(places):
    """Many round dots in one path."""
    return "".join(f"M{number(x, 1)} {number(y, 1)}h0" for x, y in places)


class Scene:
    def __init__(self, narrow, day, seed=None):
        self.width, self.height, self.scale = (390, 330, 0.98) if narrow else (846, 340, 1.24)
        self.narrow, self.wide, self.tall = narrow, self.width / self.scale, self.height / self.scale
        self.fight = series(self.wide, seed=seed)
        self.period, self.ground = self.fight["period"], self.tall - 38
        self.dice, self.style, self.defs = random.Random(11), [], [figures.GRADIENTS]
        self.hello = christmas.greeting(day)
        if self.hello:
            self.style.append(christmas.STYLE)
            self.defs.append(christmas.GRADIENTS)

    def run(self, name, track, form, still, digits=1, sign=1):
        """Attach a movement to a class. `still` is what it shows without motion."""
        frames, easing = track.css(name, form, self.period, digits, sign)
        self.style.append(f".{name}{{{form.format(*(still if isinstance(still, tuple) else (still,)))};"
                          f"animation:{name} {number(self.period)}s {easing} infinite}}{frames}")

    # ---- the place ---------------------------------------------------------------------

    def pine(self, x, base, tall):
        """Three layers of branches, and the snow on them."""
        layers, caps = [], []
        for top, part in ((1, 0.62), (0.76, 0.82), (0.5, 1)):
            w, peak = tall * 0.3 * part, f"M{number(x, 1)} {number(base - tall * top, 1)}"
            layers.append(f"{peak}l{number(w, 1)} {number(tall * 0.42, 1)}h{number(-2 * w, 1)}Z")
            caps.append(f"{peak}l{number(w * 0.5, 1)} {number(tall * 0.21, 1)}l{number(-w * 0.45, 1)} {number(-tall * 0.05, 1)}Z")
        return "".join(layers), "".join(caps)

    def place(self):
        w, h, edge, dice = self.wide, self.tall, self.ground - 34, self.dice
        self.defs.append(
            f'<linearGradient id="sky" x2="0" y2="1"><stop stop-color="{BG}"/><stop offset=".55" stop-color="#072829"/>'
            f'<stop offset="1" stop-color="#11474a"/></linearGradient>'
            f'<linearGradient id="snow" x2="0" y2="1"><stop stop-color="{SNOW}"/><stop offset="1" stop-color="{SNOW2}"/></linearGradient>'
            f'<radialGradient id="moon"><stop offset=".2" stop-color="#bfe6dc" stop-opacity=".26"/>'
            f'<stop offset="1" stop-color="#bfe6dc" stop-opacity="0"/></radialGradient>'
            f'<radialGradient id="fire" cy=".9"><stop stop-color="#ffdf9e"/><stop offset=".5" stop-color="{BRASS}"/>'
            f'<stop offset="1" stop-color="#7a5522"/></radialGradient>')
        out = [f'<rect width="{number(w)}" height="{number(h)}" fill="url(#sky)"/>']
        stars = [(dice.uniform(4, w - 4), dice.uniform(6, edge * 0.62)) for _ in range(int(w / 11))]
        for k in range(3):
            out.append(f'<path class="tw{k}" d="{dots(stars[k::3])}" stroke="#cfe9e2" stroke-width="{(1.1, 1.5, 2)[k]}" '
                       f'stroke-linecap="round" opacity=".75"/>')
            self.style.append(f".tw{k}{{animation:tw {number(4.1 + 1.7 * k)}s ease-in-out {number(-1.3 * k)}s infinite}}")
        self.style.append("@keyframes tw{0%,100%{opacity:.8}50%{opacity:.3}}")
        out.append(self.aurora(w, edge))
        mx, my = w * (0.74 if not self.narrow else 0.66), 62
        out.append(f'<circle cx="{number(mx)}" cy="{my}" r="62" fill="url(#moon)"/>'
                   f'<circle cx="{number(mx)}" cy="{my}" r="15" fill="#d6ebe4"/>'
                   f'<g fill="#b4d3cb"><circle cx="{number(mx - 4)}" cy="{my - 4}" r="3.4"/>'
                   f'<circle cx="{number(mx + 5)}" cy="{my + 3}" r="2.3"/><circle cx="{number(mx - 2)}" cy="{my + 7}" r="1.7"/></g>')
        if self.hello:
            sleigh, moving = christmas.sleigh((mx, my))
            out.append(sleigh)
            self.style.append(moving)

        def ridge(base, high, step, rough):
            x, points = -step, []
            while x < w + step:
                points.append((x, base - dice.uniform(high * (1 - rough), high)))
                x += dice.uniform(0.5, 0.8) * step
                points.append((x, base - dice.uniform(0.15, 0.45) * high))
                x += dice.uniform(0.5, 0.8) * step
            return points
        peaks = ridge(edge + 6, 92, 92, 0.45)
        line = "".join(f"L{number(x, 1)} {number(y, 1)}" for x, y in peaks)
        out.append(f'<path d="M{number(peaks[0][0])} {number(edge + 8)}{line}V{number(edge + 8)}Z" fill="#0c3335"/>')
        tops = "".join(f"M{number(x, 1)} {number(y, 1)}l{number(11 + (i % 3) * 2)} 17l-6 -3l-5 5l-5 -6l-7 4Z"
                       for i, (x, y) in enumerate(peaks[::2]))
        out.append(f'<path d="{tops}" fill="#2a6262"/>')

        def along(*points):  # a part of the width, and how far below the horizon
            return " ".join(f"{number(w * part)} {number(edge + down)}" for part, down in points)
        out.append(f'<path d="M0 {number(edge - 12)}C{along((.14, -42), (.27, -32), (.4, -12))}S{along((.66, -6), (.78, -28))}'
                   f'S{along((.95, -34), (1, -20))}V{number(edge + 8)}H0Z" fill="#134446"/>')
        row = (.03, .1, .18, .26, .76, .84, .91, .98) if self.narrow else (
            .02, .055, .1, .16, .215, .27, .74, .79, .835, .885, .935, .985)
        trees = [(w * part, edge + dice.uniform(-10, 1), dice.uniform(30, 54)) for part in row]
        drawn = [self.pine(*t) for t in sorted(trees, key=lambda t: t[1])]
        out.append(f'<path d="{"".join(a for a, _ in drawn)}" fill="#0a2c2e"/><path d="{"".join(b for _, b in drawn)}" fill="#4a8d88"/>')
        # past the edges of the picture, so that its outline shows only along the top
        out.append(f'<path d="M-4 {number(edge)}H0C{along((.2, -9), (.35, 5), (.5, 0))}S{along((.82, -8), (1, 1))}h4V{number(h + 4)}H-4Z" '
                   f'fill="url(#snow)" stroke="{SNOW3}" stroke-width="1.2"/>')
        places = [(dice.uniform(0, w), dice.uniform(edge + 14, h - 6), dice.uniform(12, 30)) for _ in range(int(w / 26))]
        drifts = "".join(f"M{number(x, 1)} {number(y, 1)}q{number(s, 1)} {number(-s * .16, 1)} {number(2 * s, 1)} 0" for x, y, s in places)
        out.append(f'<path d="{drifts}" stroke="{SNOW3}" stroke-opacity=".45" fill="none" stroke-linecap="round"/>')
        return "".join(out)

    def aurora(self, w, edge):
        """Northern lights, as a curtain of thin rays."""
        self.defs.append(f'<linearGradient id="ray" x2="0" y2="1"><stop stop-color="{TEAL[2]}" stop-opacity="0"/>'
                         f'<stop offset=".78" stop-color="{TEAL[3]}" stop-opacity=".62"/>'
                         f'<stop offset="1" stop-color="{TEAL[4]}" stop-opacity="0"/></linearGradient>')
        rays = ([], [], [])
        for k in range(int(w / 4.5)):
            x = 4.5 * k
            bottom = edge * 0.63 + 15 * math.sin(x / 71 + 0.4) + 6 * math.sin(x / 29 + 2)
            tall = 62 + 24 * math.sin(x / 47 + 1) + 7 * math.sin(x / 9)
            glow = 0.5 + 0.5 * math.sin(x / 108 - 0.9)
            if glow > 0.06:
                rays[k // 5 % 3].append(f'<rect x="{number(x, 1)}" y="{number(bottom - tall, 1)}" width="2" height="{number(tall, 1)}" '
                                        f'opacity="{number(glow)}"/>')
        for k in range(3):
            self.style.append(f".ray{k}{{animation:glow {number(7.3 + 2.9 * k)}s ease-in-out {-2 * k}s infinite}}")
        self.style.append("@keyframes glow{0%,100%{opacity:1}50%{opacity:.45}}")
        return "".join(f'<g class="ray{k}" fill="url(#ray)">{"".join(r)}</g>' for k, r in enumerate(rays))

    def igloo(self):
        x, base = self.wide / 2, self.ground - 24
        rows = ("M-42.5 -17H42.5M-34.5 -32H34.5M-28 0V-17M-10 0V-17M10 0V-17M28 0V-17M-37 -17L-31 -32"
                "M-19 -17L-16 -32M0 -17V-32M19 -17L16 -32M37 -17L31 -32M-9 -32L-7 -45M9 -32L7 -45")
        beside = christmas.tree(x + 62, base + 1, 98) + christmas.presents(x + 76, base + 9) if self.hello else ""
        return (f'{beside}<g transform="translate({number(x)} {number(base)})"><path d="M-54 2q54 9 108 0Z" fill="{SNOW2}"/>'
                f'<path d="M-46 0A46 46 0 0 1 46 0Z" fill="#4c918c"/>'
                f'<path d="M-46 0A46 46 0 0 1 8 -45.3A54 54 0 0 0 -24 0Z" fill="#6cb0a9" fill-opacity=".5"/>'
                f'<path d="{rows}" stroke="#2c6a68" fill="none"/><path d="M-19 2V-8A19 19 0 0 1 19 -8V2Z" fill="#5ea39d"/>'
                f'<path d="M-12.5 2V-7A12.5 12.5 0 0 1 12.5 -7V2Z" '
                f'fill="url(#fire)"/>{christmas.igloo_lights() if self.hello else ""}{self.chick()}</g>')

    def chick(self):
        """Sits on the igloo and follows every ball."""
        gaze, hop = Track(0), Track(0)
        flights = sorted((f[0].start, f[1], p.side) for p in self.fight["penguins"] for f in p.flights if f[1])
        for start, end, side in flights:
            gaze.move(start - 0.12, (0.2, -side), (max(0.35, end - start + 0.12), side, SMOOTH))
        for now, _ in self.fight["results"]:
            gaze.move(now + 0.5, (0.3, 0))
            hop.move(now + 0.35, *(s for k in range(5) for s in ((k * 0.42 + 0.21, 9, RISE), (k * 0.42 + 0.42, 0, FALL))))
        gaze.move(self.period - 0.6, (0.5, 0))
        self.run("cg", gaze, "transform:translateX({}px)", 0, 2, 2.3)
        self.run("cp", gaze, "transform:translateX({}px)", 0, 2, 0.9)
        self.run("ct", gaze, "transform:rotate({}deg)", 0, 1, 7)
        self.run("ch", hop, "transform:translateY({}px)", 0, 1, -1)
        self.style.append(".cb{animation:blink 5.3s linear 1s infinite}")
        return (f'<g transform="translate(0 -45)"><g class="ch"><g class="ct">{figures.chick(christmas.ELF if self.hello else "")}</g></g>'
                f'</g>')

    def snowfall(self):
        out, w, h = [], self.wide, self.tall
        for k, (count, size, seconds, faint) in enumerate(((0.075, 1.5, 19, 0.45), (0.05, 2.3, 13, 0.6), (0.018, 3.6, 9, 0.75))):
            flakes = [(self.dice.uniform(-20, w), self.dice.uniform(0, h)) for _ in range(int(w * count))]
            out.append(f'<path class="sn{k}" d="{dots(flakes + [(x, y - h) for x, y in flakes])}" stroke="#dcefe9" '
                       f'stroke-opacity="{faint}" stroke-width="{size}" stroke-linecap="round"/>')
            drift = 24 * (k + 1) / 2
            way = ((0, 0), (drift / 2, h / 4), (0, h / 2), (-drift / 2, h * 3 / 4), (0, h))
            steps = "".join(f"{25 * n}%{{transform:translate({number(x)}px,{number(y)}px)}}" for n, (x, y) in enumerate(way))
            self.style.append(f".sn{k}{{animation:sn{k} {seconds}s linear infinite}}@keyframes sn{k}{{{steps}}}")
        return "".join(out)

    # ---- the penguins ------------------------------------------------------------------

    def face(self, key, penguin, foe):
        """Every expression is there all the time, and one of them is shown. The eyes follow the ball."""
        out = []
        for i, (look, drawing) in enumerate(figures.looks(key + "k").items()):
            shown = Track(int(look == "calm"))
            for now, name in penguin.faces[1:]:
                value = int(name == look)
                if value != shown.keys[-1][1]:
                    shown.keys[-1][2] = HOLD
                    shown.keys.append([now, value, HOLD])
            self.run(f"{key}e{i}", shown, "opacity:{}", int(look == "calm"))
            out.append(f'<g class="{key}e{i}">{drawing}</g>')
        gaze = Track((0, 0))
        for ball, end, _ in foe.flights:
            flight = end - ball.start
            gaze.move(ball.start + 0.08, (0.2, (1.4, -2.4)), (max(0.4, flight - 0.05), (1.2, 1.6)), (flight + 0.6, (0, 0)))
        self.run(key + "g", gaze, "transform:translate({}px,{}px)", (0, 0))
        self.style.append(f".{key}k{{animation:blink {3.7 if key == 'a' else 4.6}s linear infinite}}")
        return f'<g class="{key}g">{"".join(out)}</g>'

    def clothes(self, key):
        """What tells them apart, from the back to the front: behind the body, around the neck, on the head."""
        if key == "a":
            self.style.append(".tail{animation:tail 2.3s ease-in-out infinite}@keyframes tail{0%,100%{transform:rotate(4deg)}"
                              "50%{transform:rotate(-13deg)}}")
            return figures.TAIL, figures.SCARF, christmas.ANTLERS if self.hello else figures.CREST
        return "", "", christmas.SANTA if self.hello else figures.BOBBLE

    def penguin(self, key, penguin, foe, holds):
        run, home = self.run, penguin.home
        run(key + "x", penguin.x, "transform:translateX({}px)", number(home))
        run(key + "u", penguin.up, "transform:translateY({}px)", 0, 1, -1)
        run(key + "t", penguin.turn, "transform:rotate({}deg)", 0)
        run(key + "b", penguin.body, "transform:scale({},{})", (1, 1), 3)
        run(key + "a", penguin.arm, "transform:rotate({}deg)", CARRY if holds else 0, 0)
        run(key + "w", penguin.wing, "transform:rotate({}deg)", 0, 0)
        run(key + "d", penguin.shade, "transform:translateX({}px)", 0)
        run(key + "s", penguin.ball, "transform:scale({})", int(holds), 2)
        run(key + "n", penguin.snow, "opacity:{}", 0, 2)
        run(key + "o", penguin.stars, "opacity:{}", 0, 2)
        run(key + "c", penguin.crown, "transform:translateX({}px)", 0)
        run(key + "i", penguin.alarm, "transform:scale({})", 0, 2)
        # the head stays more level than the body, as with real birds, and only drops when the penguin is out
        level = penguin.turn.mapped(lambda turn: min(10, max(-34, -0.5 * turn) + 3 * max(0, turn - 80)))
        run(key + "q", level, "transform:rotate({}deg)", 0, 0)
        for i in (0, 1):
            run(f"{key}f{i}", penguin.feet[i], "transform:translateY({}px)", 0, 1, -1)
        behind, neck, hat = self.clothes(key)
        star = "M0 -4.6L1.3 -1.5L4.6 -1.3L2.1 .9L2.9 4.2L0 2.4L-2.9 4.2L-2.1 .9L-4.6 -1.3L-1.3 -1.5Z"
        orbit = "".join(f'<path class="orbit" style="animation-delay:-{number(0.6 * k)}s" d="{star}" fill="{BRASS}"/>' for k in range(3))
        feet = "".join(f'<g transform="translate({x} 0)"><path class="{key}f{i}" d="{FOOT}" fill="{(ORANGE2, ORANGE)[i]}"/></g>'
                       for i, x in enumerate((-12, 11)))
        held = f'<g transform="translate(0 {HAND})"><circle class="{key}s" r="7" fill="{SNOWY}" stroke="{SHADOW}"/></g>'
        head = (f'<g transform="translate(3 -46)"><g class="{key}q">'
                f'<g transform="translate(-3 46)">{figures.head(self.face(key, penguin, foe))}'
                f'{hat}<g class="{key}n">{figures.SPLASH}</g></g></g></g>')
        body = (f'{behind}{figures.flipper(key + "w", -SHOULDER[0] - 1, -SHOULDER[1] + 1, -REST)}{figures.torso()}{neck}{head}'
                f'{figures.flipper(key + "a", SHOULDER[0], -SHOULDER[1], REST, held)}')
        return (f'<g class="{key}x"><g transform="scale({penguin.side} .2)">'
                f'<circle class="{key}d" r="33" fill="#0a2c2e" fill-opacity=".5"/></g>'
                f'<g class="{key}u"><g transform="scale({penguin.side} 1)"><g class="{key}t">{feet}<g class="{key}b">{body}</g></g></g>'
                f'<g transform="translate({4 * penguin.side} -124)"><g class="{key}i">'
                f'<path d="M0 -13V-4M0 1.6h0" stroke="{BRASS}" stroke-width="4.4" stroke-linecap="round"/></g></g>'
                f'<g class="{key}o"><g class="{key}c"><g transform="translate(0 -64)">{orbit}</g></g></g></g></g>')

    # ---- the snowballs -------------------------------------------------------------------

    def ball(self, key, penguin, still):
        x, y = Track(AWAY), Track(0)
        at, size, fade = Track((AWAY, 0)), Track(0.2), Track(0)
        for ball, end, how in penguin.flights:
            if end is None:
                continue
            top = ball.start + ball.vy / GRAVITY
            x.keys[-1][2] = HOLD
            x.keys += [[ball.start, ball.x, LINEAR], [end, ball.at(end)[0], HOLD], [end + 0.002, AWAY, LINEAR]]
            y.keys[-1][2] = HOLD
            path = Track(0)
            path.keys = [[ball.start, ball.y, RISE], [top, ball.at(top)[1], FALL], [ball.lands, ball.at(ball.lands)[1], LINEAR]]
            path.cut(end)
            y.keys += path.keys
            for track in (at, size, fade):
                track.keys[-1][2] = HOLD
            at.keys.append([end, ball.at(end), LINEAR])
            size.keys += [[end, 0.3, OUT], [end + 0.5, {"hit": 1.25, "crash": 1.05, "ground": 0.8}[how], LINEAR]]
            fade.keys += [[end, 1, SMOOTH], [end + 0.5, 0, LINEAR]]
        for track in (x, y, at, size, fade):
            track.keys.sort(key=lambda k: k[0])
        self.run(f"{key}bx", x, "transform:translateX({}px)", number(still[0]))
        self.run(f"{key}by", y, "transform:translateY({}px)", number(-still[1]), 1, -1)
        self.run(f"{key}pa", at.mapped(lambda v: (v[0], -v[1])), "transform:translate({}px,{}px)", (AWAY, 0))
        self.run(f"{key}ps", size, "transform:scale({})", 1, 2)
        self.run(f"{key}pf", fade, "opacity:{}", 0, 2)
        bits = [(19, -7), (11, -17), (-3, -22), (-15, -13), (-19, 1), (-10, 10), (7, 11), (22, 6), (5, -6), (-6, -4)]
        burst = "".join(f'<circle cx="{a}" cy="{b}" r="{number(4.6 - 0.75 * (i % 4))}"/>' for i, (a, b) in enumerate(bits))
        ghosts = "".join(f'<g class="{key}bx" style="animation-delay:{number(0.032 * k)}s">'
                         f'<circle class="{key}by" style="animation-delay:{number(0.032 * k)}s" r="{number(6.5 - 1.4 * k)}" fill="#fff" '
                         f'fill-opacity="{(1, .4, .2)[k]}"/></g>'
                         for k in (2, 1, 0))
        return f'{ghosts}<g class="{key}pa"><g class="{key}ps"><g class="{key}pf" fill="#fff">{burst}</g></g></g>'

    # ---- the score ---------------------------------------------------------------------

    def score(self, i, key, penguin):
        """A name and three hearts, in the corner on its own side."""
        side, begins, results = penguin.side, self.fight["begins"], self.fight["results"]
        edge = 22 if side > 0 else self.width - 22
        out = [text(NAMES[i], edge, 37, 11.5, INK, anchor="start" if side > 0 else "end")]
        for n in range(LIVES):
            beat = Track(1)
            for match, (over, _) in enumerate(results):
                lost = [t for t, left in penguin.lost if left == n and begins[match] <= t <= over]
                if lost:
                    beat.move(lost[0], (0.1, 1.45, OUT), (0.36, 0, SMOOTH))
                    again = begins[match + 1] if match + 1 < len(begins) else self.period
                    beat.move(again - 0.75 + 0.14 * n, (0.32, 1, BOUNCE))
            self.run(f"{key}h{n}", beat, "transform:scale({})", 1, 2)
            out.append(f'<g transform="translate({edge + side * (9 + 22 * n)} 57)">'
                       f'<path d="{HEART}" fill="{BG}" stroke="{LINE2}" stroke-width="1.2"/>'
                       f'<path class="{key}h{n}" d="{HEART}" fill="{CORAL}"/></g>')
        shown = Track(0)
        for now, winner in results:
            if winner == i:
                shown.move(now + 0.7, (0.35, 1), (2.9, 1), (3.3, 0))
        self.run(f"{key}v", shown, "opacity:{}", 0, 2)
        verdict = text(f"{NAMES[i]} wins", self.width / 2, 104 if self.narrow else 76, 17, BRASS, anchor="middle")
        out.append(f'<g class="{key}v">{verdict}</g>')
        return "".join(out)

    def drawing(self):
        left, right = self.fight["penguins"]
        ground, middle = number(self.ground), self.wide / 2
        self.style.append("@keyframes blink{0%,93%,100%{transform:scaleY(1)}96%{transform:scaleY(.08)}}"
                          ".orbit{animation:orbit 1.8s linear infinite}@keyframes orbit{0%,100%{transform:translate(21px,0) scale(1)}"
                          "25%{transform:translate(0,6px) scale(1.15)}50%{transform:translate(-21px,0) scale(1)}"
                          "75%{transform:translate(0,-6px) scale(.7)}}")
        body = (f'<g transform="scale({self.scale})">{self.place()}{self.igloo()}<g transform="translate(0 {ground})">'
                f'{self.penguin("a", left, right, False)}{self.penguin("b", right, left, True)}'
                f'{self.ball("a", left, (middle + 20, 128))}{self.ball("b", right, (AWAY, 0))}</g>{self.snowfall()}</g>'
                f'{self.score(0, "a", left)}{self.score(1, "b", right)}')
        order = ", ".join(f"{NAMES[w]} {word}" for (_, w), word in zip(self.fight["results"], ("the first", "the second", "the third")))
        if self.hello:
            body += text(self.hello, self.width / 2, 37, 11.5, BRASS, anchor="middle")
        scene = f"{self.hello}. {NAMES[0]} wears antlers and {NAMES[1]} a Santa hat, next to a lit tree. " if self.hello else ""
        description = (f"{scene}Two penguins, {NAMES[0]} with a scarf and {NAMES[1]} with a hat, throw snowballs at each other and "
                       f"dodge. Each has three lives. A computer played these matches with random moves. Won by: {order}.")
        return document(self.width, self.height, "Snowball fight", description, "".join(self.style), "".join(self.defs), body)


def draw(data, narrow=False):
    return Scene(narrow, data["now"], data.get("seed")).drawing()
