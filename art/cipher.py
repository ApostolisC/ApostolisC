"""What is new in DockVault, as you read it and as it is stored.

A line moves across the newest release notes. Behind it the words turn into
ciphertext, and on the way back they are readable again. The ciphertext is the same
text, encrypted with a SHAKE256 key stream made from the release number, and cut off
where the line ends. It is a drawing, not the way DockVault encrypts anything.
"""

import base64
import hashlib

from .canvas import BRASS, INK, INK2, INK3, TEAL, Loop, day_month, document, text
from .letters import fit, known, letters, measure, number, wrap, write

SLOW = "cubic-bezier(.45,0,.3,1)"
SIZE = 11.5


def seal(words, tag, index):
    plain = words.encode()
    stream = hashlib.shake_256(f"{tag}/{index}".encode()).digest(len(plain))
    return base64.b64encode(bytes(a ^ b for a, b in zip(plain, stream))).decode()


def notes(data, limit):
    news = data["highlights"]
    if news:
        return known(news["tag"]), news["date"], [(known(lead), known(rest)) for lead, rest in news["items"][:limit]]
    date, tag = data["releases"][0]
    return known(tag), date, [(known(t), f", released {day_month(d)} {d.year}") for d, t in data["releases"][:limit]]


def draw(data, narrow=False):
    width = 390 if narrow else 846
    left, right = (24, 366) if narrow else (32, 814)
    tag, date, items = notes(data, 5 if narrow else 6)

    # lay out the lines: each is (words, how many letters belong to the bold lead, item number)
    lines, y = [], (114 if narrow else 98)
    for index, (lead, rest) in enumerate(items):
        words = lead + rest
        parts = wrap(fit(words, SIZE, (right - left) * 2.7), SIZE, right - left) if narrow else [fit(words, SIZE, right - left)]
        done = 0
        for part in parts:
            lines.append((part, max(0, len(lead) - done), index, y))
            done += len(part) + 1
            y += 20 if narrow else 30
        y += 13 if narrow else 0
    bottom = y - (33 if narrow else 30) + 18
    height = bottom + 46

    bright, soft, hidden, codes = [], [], [], {}
    for part, lead, index, baseline in lines:
        marks = list(letters(part, left, baseline, SIZE))
        bright += marks[:lead]
        soft += marks[lead:]
        code = codes.setdefault(index, iter(seal(items[index][0] + items[index][1], tag, index)))
        shown, goal = "", min(right - left, measure(part, SIZE) * 1.12)
        for c in code:
            if measure(shown + c, SIZE) > goal:
                break
            shown += c
        hidden.append(write(shown, left, baseline, SIZE))
    hidden = "".join(hidden)

    near, far = left - 12, right + 12
    loop = Loop(0, 27)
    path = [(0, far), (0.8, far, SLOW), (7.2, near), (19.6, near, SLOW), (26, far), (27, far)]
    move = loop.add("sweep", "transform:translateX({}px)", path)
    back = loop.add("still", "transform:translateX({}px)", [(p[0], -p[1], *p[2:]) for p in path])
    read = loop.add("read", "opacity:{}", [(0, 0), (2.2, 0), (3.2, 1), (23.4, 1), (24.4, 0), (27, 0)])
    kept = loop.add("kept", "opacity:{}", [(0, 1), (3, 1), (4, 0), (21.8, 0), (22.8, 1), (27, 1)])
    style = (f".go{{transform:translateX({near}px);animation:{move}}}.no{{transform:translateX({-near}px);animation:{back}}}"
             f".read{{animation:{read}}}.kept{{opacity:0;animation:{kept}}}{loop.css()}")
    top = 88 if narrow else 74
    box = f'y="{top}" height="{number(bottom - top + 8)}"'
    defs = (f'<path id="code" class="e" d="{hidden}"/><clipPath id="after"><rect x="0" width="900" {box}/></clipPath>'
            f'<clipPath id="before"><rect x="-900" width="900" {box}/></clipPath>'
            f'<clipPath id="edge"><rect x="-34" width="34" {box}/></clipPath>')

    def window(name, content):
        return f'<g class="go"><g clip-path="url(#{name})"><g class="no">{content}</g></g></g>'

    release = tag.lstrip("v")
    title = text(f"New in DockVault {release}", left, 48, 15, INK, 1.9)
    when = f"{day_month(date)} {date.year}"
    title += text(when, left, 70, 9.5, INK3) if narrow else text(when, right, 48, 9.5, INK3, anchor="end")
    foot = number(bottom + 25)
    body = (title
            + window("after", f'<path class="e" d="{"".join(soft)}" stroke="{INK2}" stroke-width="1.35"/>'
                              f'<path class="e" d="{"".join(bright)}" stroke="{INK}" stroke-width="1.55"/>')
            + window("before", f'<use href="#code" stroke="{TEAL[2]}" stroke-width="1.35"/>')
            + window("edge", f'<use href="#code" stroke="{BRASS}" stroke-width="1.45"/>')
            + f'<g class="go"><path d="M0 {top}V{number(bottom + 8)}" stroke="{BRASS}" stroke-width="1.4"/>'
              f'<path d="M-5 {number(bottom + 15)}L0 {number(bottom + 8)}L5 {number(bottom + 15)}Z" fill="{BRASS}"/>'
              f'<g class="read">{text("as you read it", 12, float(foot), 9.5, INK3)}</g>'
              f'<g class="kept">{text("as it is stored", -12, float(foot), 9.5, INK3, anchor="end")}</g></g>')
    summary = " ".join(f"{lead}{rest}" for lead, rest in items)
    return document(width, round(height), f"New in DockVault {release}", summary, style, defs, body)
