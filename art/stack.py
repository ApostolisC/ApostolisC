"""What I work with, as the wheels of a lock taken apart. One wheel for each layer.

The wheels turn into line one after the other, and each one lights up its own list. When
all the gates are in line, a pin drops through the whole stack.
"""

import math

from .canvas import BG, BRASS, BRASS2, BRASS3, FACE, INK, INK2, INK3, LINE2, TEAL, document, sector, spoke, text
from .letters import number, wrap
from .motion import LINEAR, OUT, SWING, Track

# a layer, what I use most, and what else I have used
LAYERS = (
    ("Languages", "Python, JavaScript, TypeScript, SQL",
     "also Java, Dart, Bash"),
    ("Backend and data", "FastAPI, Pydantic, SQLAlchemy, PostgreSQL, Redis",
     "also Paramiko, Flask, Celery, MySQL, Prisma, Weaviate"),
    ("Web, desktop and mobile", "Plain JavaScript, React, Next.js, Electron, browser extensions",
     "also Tailwind CSS, TanStack, WebRTC, Qt, Angular, Flutter"),
    ("Cryptography and sign-in", "AES-256-GCM, ECDH P-384, HKDF, Argon2id, passkeys",
     "also Web Crypto, OpenID Connect, X25519 with ML-KEM-768 for connections"),
    ("Machine learning", "PyTorch, Transformers, scikit-learn, sentence-transformers",
     "also the Claude and OpenAI APIs"),
    ("Testing and delivery", "Docker, GitHub Actions, pytest, Playwright, CodeQL, Grype",
     "also SBOMs, signed releases, Azure with Bicep, Cloudflare Workers"),
)

FLAT = 0.27  # how flat the wheels look from the side
HEAVY = (0.55, 0, 0.2, 1)
START, REST, STEP = 3.2, 3.4, 4.0  # seconds: the opening, the pause with the pin down, and each wheel
APART = (-152, 214, -97, 141, -236, 108)  # how far each wheel is turned away
TEETH = (60, 48, 72, 40, 90, 54)


class Pack:
    def __init__(self, narrow):
        self.narrow = narrow
        self.width = 390 if narrow else 846
        self.radius, self.thick, self.cx = (38, 5, 60) if narrow else (106, 9, 148)
        self.left = 118 if narrow else 312  # where the text starts
        self.style, self.defs = [], []
        self.rows, y = [], 46
        for title, most, also in LAYERS:
            room = self.width - self.left - (20 if narrow else 28)
            lines = [(title, 11.5, 0, 0)]
            for words, size, ink, gap in ((most, 11.5, 1, 22 if not narrow else 21), (also, 9.5, 2, 20 if not narrow else 19)):
                for line in wrap(words, size, room):
                    lines.append((line, size, ink, gap))
            tall = sum(gap for *_, gap in lines)
            self.rows.append((y, tall, lines))
            y += tall + (33 if not narrow else 40)
        self.height = round(y - (33 if not narrow else 40) + 38)
        self.period = REST + 2 + STEP * len(LAYERS) + 1.2

    def run(self, name, track, form, still, digits=1, before=""):
        frames, easing = track.css(name, form, self.period, digits)
        self.style.append(f".{name}{{{form.format(*(still if isinstance(still, tuple) else (still,)))};"
                          f"animation:{before}{name} {number(self.period)}s {easing} {START}s infinite}}{frames}")

    def middle(self, i):
        """The height of a wheel: beside the middle of its text."""
        y, tall, _ = self.rows[i]
        return y + tall / 2 - 5 if not self.narrow else y + 12

    def begins(self, i):
        return REST + 2 + STEP * i

    def wheel(self, i):
        r, flat, thick = self.radius, self.radius * FLAT, self.thick
        away = APART[i]
        turn = Track(0).move(REST + 0.35, (1.35, away, HEAVY)).move(self.begins(i), (1.15, 1.6 if away < 0 else -1.6, HEAVY), (1.5, 0))
        self.run(f"t{i}", turn, "transform:rotate({}deg)", 0)

        # the gate as it passes along the front edge
        slot, moments = Track((0, 0, 1)), []
        for start in (REST + 0.35, self.begins(i)):
            moments += [start + k / 14 for k in range(23)]
        for now in moments:
            a = math.radians(turn.at(now))
            front = math.cos(a)
            x, y, _ = slot.keys[-1][1]
            if front > 0:
                x, y = -r * math.sin(a), flat * (front - 1)
            slot.keys.append([now, (x, y, max(front, 0)), LINEAR])
        self.run(f"g{i}", slot, "transform:translate({}px,{}px) scale({},1)", (0, 0, 1), 2)

        lit = Track(0).move(self.begins(i) + 0.25, (0.5, 1), (STEP - 0.45, 1), (STEP + 0.05, 0))
        self.run(f"l{i}", lit, "opacity:{}", 0, 2)

        half = 5.5 if not self.narrow else 8
        angles = (360 * k / TEETH[i] + 270 for k in range(TEETH[i]))
        teeth = "".join(spoke(r * 0.885, r * 0.97, a) for a in angles if abs((a - 90) % 360 - 180) > half + 1.5)
        inner = "".join(spoke(r * 0.36, r * 0.62, 360 * k / 24) for k in range(24)) if i % 2 else "".join(
            f'M{number(r * 0.5 * math.cos(a), 1)} {number(r * 0.5 * math.sin(a), 1)}h.01' for a in (math.tau * k / 18 for k in range(18)))
        ring = sector(r * 0.79, r, 270 + half, 630 - half)

        def rim(colour, weight):
            return (f'<path d="M{-r} 0A{r} {number(flat)} 0 0 0 {r} 0V{thick}A{r} {number(flat)} 0 0 1 {-r} {thick}Z" fill="none" '
                    f'stroke="{colour}" stroke-width="{weight}"/>'
                    f'<g transform="scale(1 {FLAT})"><circle r="{r}" fill="none" stroke="{colour}" stroke-width="{weight}" '
                    f'vector-effect="non-scaling-stroke"/>'
                    f'<g class="t{i}"><path d="{teeth}" stroke="{colour}" stroke-width="{1.5 if not self.narrow else 1.1}"/></g></g>')
        y = number(self.middle(i))
        rod = number(self.middle(i) - self.middle(i - 1)) if i else (24 if not self.narrow else 16)
        thin = 6 if not self.narrow else 3.2
        oval, gap = f"{thin} {number(thin * FLAT)} 0 0", r * math.sin(math.radians(half))
        head = "" if i else f'<path d="M{-thin} -{rod}a{oval} 1 {2 * thin} 0a{oval} 1 {-2 * thin} 0Z" fill="#4d8480"/>'
        return (f'<g transform="translate({self.cx} {y})">'
                f'<g class="land" style="animation-delay:{number(0.15 + 0.16 * (len(LAYERS) - 1 - i))}s">'
                f'<path d="M{-r} 0A{r} {number(flat)} 0 0 0 {r} 0V{thick}A{r} {number(flat)} 0 0 1 {-r} {thick}Z" fill="url(#side)" '
                f'stroke="{TEAL[1]}"/>'
                f'<g transform="translate(0 {number(flat)})">'
                f'<path class="g{i}" d="M{number(-gap, 1)} -.6h{number(2 * gap, 1)}v{thick + 1.2}h{number(-2 * gap, 1)}Z" fill="{BG}"/></g>'
                f'<g transform="scale(1 {FLAT})"><circle r="{r}" fill="url(#top)"/><g class="t{i}">'
                f'<path d="{ring}" fill="{TEAL[0]}" fill-opacity=".55" stroke="{TEAL[1]}" stroke-width="1"/>'
                f'<path d="{teeth}" stroke="{TEAL[2]}" stroke-width="{1.5 if not self.narrow else 1.1}"/>'
                f'<path d="{inner}" stroke="{TEAL[1]}" stroke-width="{(5, 1.4)[i % 2] if not self.narrow else (2.4, .9)[i % 2]}" '
                f'stroke-linecap="round"/>'
                f'<path d="{sector(r * 0.79, r + 1, 270 - half, 270 + half)}" fill="{BG}"/></g>'
                f'<circle r="{number(r * 0.2)}" fill="{FACE}" stroke="{TEAL[1]}"/></g>'
                f'<g class="l{i}">{rim(BRASS, 1.5)}</g>'
                f'<path d="M{-thin} 0a{oval} 0 {2 * thin} 0V-{rod}H{-thin}Z" fill="url(#rod)"/>{head}</g></g>')

    def pin(self):
        """Drops through the gates when they are all in line."""
        top, low = self.middle(0) + self.radius * FLAT, self.middle(len(LAYERS) - 1) + self.radius * FLAT + self.thick
        half, over = (4.5, 25) if not self.narrow else (2.6, 17)
        up = -(low + 40)
        aligned = self.begins(len(LAYERS)) + 0.15
        drop = Track(0).move(REST - 0.15, (0.55, up, SWING)).move(aligned, (0.5, 0, SWING), (0.6, -5, OUT), (0.7, 0, SWING))
        self.run("pin", drop, "transform:translateY({}px)", 0, 1, "fall .6s cubic-bezier(.5,0,.8,.5) 1.7s backwards,")
        self.style.append(f"@keyframes fall{{from{{transform:translateY({number(up)}px)}}}}")
        return (f'<g transform="translate({self.cx} 0)"><g class="pin">'
                f'<path d="M{-half} {number(top - over)}H{half}V{number(low + 7)}L0 {number(low + 13)}L{-half} {number(low + 7)}Z" '
                f'fill="url(#brass)"/>'
                f'<rect x="{-2.5 * half}" y="{number(top - over - 7)}" width="{5 * half}" height="8" rx="1.5" fill="url(#brass)" '
                f'stroke="{BRASS3}" stroke-width=".8"/></g></g>')

    def lists(self, i):
        y, tall, lines = self.rows[i]
        middle, start = self.middle(i), self.cx + self.radius
        bar = self.left - 14

        words, base = ["", "", ""], y
        for line, size, ink, gap in lines:
            base += gap
            words[ink] += text(line, self.left, base, size, "inherit")
        self.defs += [f'<g id="r{i}{ink}">{part}</g>' for ink, part in enumerate(words)]

        def layer(inks, metal, weight):  # the same words in two colours
            return (f'<path d="M{start + 5} {number(middle)}H{bar}M{bar} {y - 12}V{number(y + tall + 2)}" stroke="{metal}" '
                    f'stroke-width="{weight}"/>'
                    + "".join(f'<use href="#r{i}{ink}" stroke="{colour}"/>' for ink, colour in enumerate(inks)))
        return (f'<g class="show" style="animation-delay:{number(0.5 + 0.14 * i)}s">{layer((INK, INK2, INK3), LINE2, 1)}<g '
                f'class="l{i}">{layer((BRASS, INK, INK2), BRASS2, 1.2)}</g></g>')

    def drawing(self):
        order = range(len(LAYERS) - 1, -1, -1)
        body = "".join(self.wheel(i) for i in order) + self.pin() + "".join(self.lists(i) for i in range(len(LAYERS)))
        self.style.append(".land{animation:land .8s cubic-bezier(.3,0,.2,1) backwards}@keyframes land{from{transform:translateY(-46px);opacity:0}}"
                          ".show{animation:show .9s ease-out backwards}@keyframes show{from{opacity:0}}")
        defs = (f'<linearGradient id="side"><stop stop-color="#0a2c2c"/><stop offset=".3" stop-color="#1c6460"/>'
                f'<stop offset=".62" stop-color="#0e403e"/><stop offset="1" stop-color="#072323"/></linearGradient>'
                f'<linearGradient id="top" x2="1" y2=".6"><stop stop-color="#0f4442"/><stop offset=".5" stop-color="#0a2f2f"/>'
                f'<stop offset="1" stop-color="#06201f"/></linearGradient>'
                f'<linearGradient id="rod"><stop stop-color="#16403f"/><stop offset=".35" stop-color="#5b9590"/>'
                f'<stop offset="1" stop-color="#123332"/></linearGradient>'
                f'<linearGradient id="brass"><stop stop-color="{BRASS2}"/><stop offset=".38" stop-color="#f3d592"/>'
                f'<stop offset="1" stop-color="{BRASS2}"/></linearGradient>')
        description = " ".join(f"{title}: {most}, {also}." for title, most, also in LAYERS)
        return document(self.width, self.height, "What I work with", description, "".join(self.style), defs + "".join(self.defs), body)


def draw(data, narrow=False):
    return Pack(narrow).drawing()
