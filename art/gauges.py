"""Three instruments: contributions by year, by day of the week, and code by language."""

from .canvas import BRASS, INK, INK2, INK3, LINE, LINE2, TEAL, Loop, day_month, document, text
from .letters import known, number

SLIDE = "cubic-bezier(.6,0,.2,1)"
DAYS = ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")
WIDE = 240
MARKS = 60


def bars(name, title, items, rest, step):
    """Upright bars with a pointer that visits each one. `rest` is where it stands without motion."""
    loop = Loop(1.6, step * len(items))
    pitch = WIDE / len(items)
    most = max(v for _, v in items) or 1
    out, style = [text(title, 0, 0, 11, INK2)], []
    centres = [pitch * (i + 0.5) for i in range(len(items))]
    order = [(rest + k) % len(items) for k in range(len(items) + 1)]
    points = []
    for k, i in enumerate(order[:-1]):
        points += [(k * step, centres[i]), ((k + 1) * step - 0.9, centres[i], SLIDE)]
    points.append((loop.period, centres[order[-1]]))
    style.append(f".{name}p{{transform:translateX({number(centres[rest])}px);animation:{loop.add(name + 'p', 'transform:translateX({:.1f}px)', points)}}}")
    loop.add(name + "o", "opacity:{}", [(0, 1), (step - 0.9, 1), (step - 0.4, 0), (loop.period - 0.5, 0), (loop.period, 1)])
    for i, (label, value) in enumerate(items):
        tall = 112 * value / most
        x, w = centres[i], pitch - 13
        left = round(x - w / 2)  # whole pixels, so the lines stay sharp
        lines = "".join(f"M{left + 1 + 3 * k} 0V{number(-tall)}" for k in range(int(w // 3) + 1)) if tall >= 0.5 else ""
        delay = ((i - rest) % len(items)) * step

        def layer(ink, note, metal):
            return (f'<g transform="translate(0 146)"><path class="{name}b" style="animation-delay:{number(0.2 + 0.09 * i)}s" d="{lines}" '
                    f'stroke="{metal}" stroke-width="2"/></g>'
                    + text(f"{value:,}", x, 146 - tall - 8, 8.5, ink, 1.15, "middle")
                    + text(label, x, 168, 8.5, note, 1.15, "middle"))
        out.append(layer(INK3, INK3, TEAL[1]))
        out.append(f'<g style="opacity:{int(i == rest)};animation:{loop.use(name + "o", delay)}">{layer(INK, INK, BRASS)}</g>')
    out.append(f'<path d="M0 148.5H{WIDE}" stroke="{LINE2}"/><g class="{name}p"><path d="M-5 181L0 174L5 181Z" fill="{BRASS}"/></g>')
    style.append(f".{name}b{{animation:rise 1.3s cubic-bezier(.2,.8,.2,1) backwards}}")
    return "".join(out), "".join(style) + loop.css()


def ruler(title, shares, step):
    """A scale of sixty marks, shared out between the languages."""
    top = [(known(n), s) for n, s in shares[:2]]
    parts = [*top, ("Other", max(0.0, 1 - sum(s for _, s in top)))]
    loop = Loop(1.6, step * len(parts))
    percent = [round(100 * s) for _, s in parts]
    percent[0] += 100 - sum(percent)
    counts = [max(round(MARKS * s), int(s > 0)) for _, s in parts]  # even a small share gets a mark
    counts[0] += MARKS - sum(counts)
    gap = WIDE / MARKS
    out, style, start, centres = [text(title, 0, 0, 11, INK2)], [], 0, []
    loop.add("lo", "opacity:{}", [(0, 1), (step - 0.9, 1), (step - 0.4, 0), (loop.period - 0.5, 0), (loop.period, 1)])
    for i, ((label, _), count) in enumerate(zip(parts, counts)):
        marks = "".join(f"M{number(gap * (k + 0.5))} 146v-{(38, 26, 14)[i]}" for k in range(start, start + count))
        centres.append(gap * (start + count / 2))
        start += count
        y = 30 + 21 * i

        def layer(ink, metal):
            return (f'<path d="{marks}" stroke="{metal}" stroke-width="2"/>' + text(label, 0, y, 11, ink)
                    + text(f"{percent[i]}%", WIDE, y, 11, ink, anchor="end"))
        out.append(layer(INK2, (TEAL[2], TEAL[4], INK3)[i]))
        out.append(f'<g style="opacity:{int(i == 0)};animation:{loop.use("lo", i * step)}">{layer(INK, BRASS)}</g>')
    points = []
    for k in range(len(parts)):
        points += [(k * step, centres[k]), ((k + 1) * step - 0.9, centres[k], SLIDE)]
    points.append((loop.period, centres[0]))
    style.append(f".lp{{transform:translateX({number(centres[0])}px);animation:{loop.add('lp', 'transform:translateX({:.1f}px)', points)}}}")
    out.append(f'<path d="M0 148.5H{WIDE}" stroke="{LINE2}"/>' + text("0", 0, 168, 8.5, INK3, 1.15)
               + text("100%", WIDE, 168, 8.5, INK3, 1.15, "end") + f'<g class="lp"><path d="M-5 181L0 174L5 181Z" fill="{BRASS}"/></g>')
    return "".join(out), "".join(style) + loop.css()


def draw(data, narrow=False):
    years, week = data["years"], data["weekdays"]
    first = next((i for i, (_, n) in enumerate(years) if n), 0)
    years = years[max(first, len(years) - 7):]
    made = [bars("y", "Contributions by year", [(str(y), n) for y, n in years], len(years) - 1, 2.6),
            bars("w", "By day of the week", list(zip(DAYS, week)), week.index(max(week)), 2.6),
            ruler("Public code by language", data["languages"], 5.2)]
    width, height = (390, 962) if narrow else (846, 282)
    scale = 342 / WIDE if narrow else 1
    body = ""
    for i, (drawing, _) in enumerate(made):
        x, y = (24, 46 + i * 302) if narrow else (32 + i * 271, 48)
        body += f'<g transform="translate({x} {y}) scale({number(scale, 4)})">{drawing}</g>'
        if i and not narrow:
            body += f'<path d="M{x - 15.5} 34V{height - 54}" stroke="{LINE}"/>'
    now = data["now"]
    body += text(f"Updated {day_month(now)} {now.year} at {now:%H:%M} UTC", 24 if narrow else 32, height - 22, 8.5, INK3, 1.15)
    style = "@keyframes rise{from{transform:scaleY(0)}}" + "".join(s for _, s in made)
    description = ("Contributions by year: " + ", ".join(f"{y} {n:,}" for y, n in years) + ". By day of the week: "
                   + ", ".join(f"{d} {n:,}" for d, n in zip(DAYS, week)) + ". Public code: "
                   + ", ".join(f"{n} {100 * s:.0f}%" for n, s in data["languages"][:2]) + ".")
    return document(width, height, "GitHub activity in numbers", description, style, "", body)
