"""Christmas on the ice, from 1 December to 6 January. For the rest of the year none of this is drawn."""

import math

from .canvas import BRASS, BRASS2, TEAL, polar
from .figures import BRIM
from .letters import number

RED, RED2 = "#c9483f", "#8f2f2b"
GLOW = ("#ffd27a", "#ff8d78", "#a9f0e2")  # the lights, in three groups that take turns


def greeting(day):
    """What the sky says on this day, or nothing outside the season."""
    if day.month == 12 and day.day < 25:
        left = 25 - day.day
        return f"{left} days to Christmas" if left > 1 else "1 day to Christmas"
    if day.month == 12:
        return "Merry Christmas"
    return "Happy New Year" if day.month == 1 and day.day <= 6 else None


STYLE = ("".join(f".lamp{k}{{animation:lamp 3.6s ease-in-out {-1.2 * k:.1f}s infinite}}" for k in range(3))
         + "@keyframes lamp{0%,100%{opacity:1}50%{opacity:.32}}"
           ".tip{animation:tip 2.9s ease-in-out infinite}@keyframes tip{0%,100%{transform:rotate(3deg)}50%{transform:rotate(-7deg)}}"
           ".star{animation:lamp 5.2s ease-in-out infinite}")
GRADIENTS = (
    f'<linearGradient id="red" x2=".5" y2="1"><stop stop-color="#e2685b"/><stop offset=".55" stop-color="{RED}"/>'
    f'<stop offset="1" stop-color="{RED2}"/></linearGradient>'
    '<linearGradient id="fir" x2="1"><stop stop-color="#0d4a42"/><stop offset=".55" stop-color="#14695b"/>'
    '<stop offset="1" stop-color="#0b3d38"/></linearGradient>'
    '<radialGradient id="halo"><stop stop-color="#ffdf9e" stop-opacity=".5"/><stop offset="1" stop-color="#ffdf9e" stop-opacity="0"/>'
    '</radialGradient>')


def at(*numbers):
    """Coordinates for a path."""
    return " ".join(number(n, 1) for n in numbers)


def lamps(places, size):
    """Small lamps with a glow around them, dealt out to the three groups."""
    out = []
    for k, colour in enumerate(GLOW):
        points = "".join(f"M{number(x, 1)} {number(y, 1)}h0" for x, y in places[k::3])
        out.append(f'<g class="lamp{k}" stroke="{colour}" stroke-linecap="round">'
                   f'<path d="{points}" stroke-opacity=".28" stroke-width="{number(size * 2.6)}"/>'
                   f'<path d="{points}" stroke-width="{size}"/></g>')
    return "".join(out)


def tree(x, base, tall):
    """A fir with snow on its branches, lamps on a wire and a star."""
    out, places, wires = [], [], []
    for k in range(4, 0, -1):  # from the lowest branches up
        low = -tall * (0.1 + 0.235 * (4 - k))
        top, wide, teeth = low - tall * 0.36, tall * (0.12 + 0.078 * k), 5 if k > 2 else 4
        bend, tip = top * 0.6 + low * 0.4, low - tall * 0.04
        edge = f"q{at(-wide / teeth, tall * 0.045, -2 * wide / teeth, 0)}" * teeth
        out.append(f'<path d="M{at(0, top)}C{at(wide * 0.3, bend, wide * 0.7, tip, wide, low)}{edge}'
                   f'C{at(-wide * 0.7, tip, -wide * 0.3, bend, 0, top)}Z" fill="url(#fir)" stroke="#0a332f" stroke-width=".8"/>')
        snow = (-wide * 0.72, low - tall * 0.05, -wide * 0.55, low - tall * 0.1, -wide * 0.42, low - tall * 0.15)
        back = (-wide * 0.5, low - tall * 0.06, -wide * 0.6, low - tall * 0.02, -wide, low)
        out.append(f'<path d="M{at(-wide, low)}C{at(*snow)}C{at(*back)}Z" fill="#dcebe7" fill-opacity=".8"/>')
        half, left, sag, right = wide * 0.74, low - tall * 0.055, low + tall * 0.03, low - tall * 0.075
        wires.append(f"M{at(-half, left)}Q{at(0, sag, half, right)}")
        for n in range(k + 1):
            part = (n + 0.5) / (k + 1)
            y = (1 - part) ** 2 * left + 2 * part * (1 - part) * sag + part ** 2 * right
            places.append((half * (2 * part - 1), y + 1.4))
    star = "L".join(at(r * math.sin(math.pi * n / 5), -r * math.cos(math.pi * n / 5)) for n, r in enumerate((8, 3.4) * 5))
    return (f'<g transform="translate({number(x)} {number(base)})"><path d="M-34 2q34 8 68 0q-34 -7 -68 0Z" fill="#17474a"/>'
            f'<path d="M-4 1V{at(-tall * 0.12)}h8V1Z" fill="#5b4028"/>{"".join(out)}'
            f'<path d="{"".join(wires)}" stroke="{BRASS2}" stroke-opacity=".8" fill="none"/>{lamps(places, 3)}'
            f'<g transform="translate(0 {at(3 - tall * 1.165)})"><circle class="star" r="20" fill="url(#halo)"/>'
            f'<path d="M{star}Z" fill="{BRASS}" stroke="#fbe3b0" stroke-width=".8" stroke-linejoin="round"/></g></g>')


def presents(x, base):
    def box(left, wide, tall, colour, ribbon):
        middle = left + wide / 2
        return (f'<path d="M{left} 0v{-tall}h{wide}v{tall}Z" fill="{colour}"/>'
                f'<path d="M{middle} 0v{-tall}" stroke="{ribbon}" stroke-width="3"/>'
                f'<path d="M{left - 1} {-tall}h{wide + 2}v4h{-wide - 2}Z" fill="{colour}"/>'
                f'<path d="M{left - 1} {-tall + 4}h{wide + 2}" stroke="#000" stroke-opacity=".18"/>'
                f'<path d="M{middle} {-tall}v4" stroke="{ribbon}" stroke-width="3"/>'
                f'<path d="M{middle} {-tall}c-2 -6 -8 -6 -7 -2c.6 2 4 2 7 2c2 -6 8 -6 7 -2c-.6 2 -4 2 -7 2" stroke="{ribbon}" '
                f'stroke-width="1.7" fill="none" stroke-linejoin="round"/>')
    return (f'<g transform="translate({number(x)} {number(base)})">'
            f'<path d="M-3 1q22 6 46 0Z" fill="#17474a"/>{box(18, 19, 13, BRASS2, "#f4e3bd")}{box(0, 15, 19, RED, "#f3d9b0")}'
            f'<g transform="translate(10 3)">{box(2, 14, 10, TEAL[3], "#f4f8f6")}</g></g>')


def igloo_lights():
    """A string of lamps over the dome, and a wreath above the door."""
    angles = range(12, 169, 12)
    wire = "M-48 -2" + "".join(f"Q{at(*polar(45.4, a - 6), *polar(48, a))}" for a in angles)
    leaves = "".join(f"M{at(*polar(5.4, 40 * k))}h0" for k in range(9))
    return (f'<path d="{wire}" stroke="#0d3b3a" fill="none"/>{lamps([polar(48, a) for a in angles], 3.4)}'
            f'<g transform="translate(0 -35)"><path d="{leaves}" stroke="#0f4f46" stroke-width="5" stroke-linecap="round"/>'
            f'<path d="M-3.6 -3.8h0M4.2 -2.2h0M-4.6 2.4h0" stroke="{BRASS}" stroke-width="2" stroke-linecap="round"/>'
            f'<path d="M0 5l-4.6 -2.4v5ZM0 5l4.6 -2.4v5Z" fill="{RED}" stroke="{RED}" stroke-width="1.2" stroke-linejoin="round"/></g>')


# ---- what they wear ----------------------------------------------------------------------

SANTA = ('<path d="M27.6 -83.6C27 -99 18 -110.6 4 -112C-10 -113.4 -22 -107 -28.6 -95.4L-22.6 -91.6C-20 -96.4 -16.6 -98 -13 -97.4'
         'C-17.4 -93 -19.4 -88.4 -19.6 -83.6C-8 -77 16 -77 27.6 -83.6Z" fill="url(#red)"/>'
         f'<path d="M-13 -97.4C-8 -96.6 -4.6 -94 -3 -90" stroke="{RED2}" stroke-width="1.6" fill="none" stroke-linecap="round"/>'
         f'<g transform="translate(-26 -93.4)"><g class="tip"><circle cx="-1.6" cy="2" r="6.2" fill="url(#wool)"/></g></g>'
         f'{BRIM}')
ANTLERS = ('<g stroke="#7d5530" stroke-width="4" fill="none" stroke-linecap="round" stroke-linejoin="round">'
           '<path d="M-9 -86C-11 -95 -15 -99 -20 -104M-13.4 -97C-10 -100 -9.6 -104 -10 -108"/>'
           '<path d="M16 -87C18 -95 22 -99 27 -103M20 -97.4C17 -100.6 17 -104 17.6 -108"/></g>'
           '<g stroke="#a97c4c" stroke-width="1.3" fill="none" stroke-linecap="round">'
           '<path d="M-9.6 -88C-11.6 -95.6 -15.4 -99.6 -19.4 -103.4M16.8 -89C18.8 -95.6 22.4 -99.4 26.4 -102.6"/></g>'
           f'<path d="M-19.6 -81.4C-12 -91 16 -93.4 26.4 -83.2" stroke="{RED2}" stroke-width="5" fill="none" stroke-linecap="round"/>'
           f'<path d="M-19.6 -82C-12 -91.6 16 -94 26.4 -83.8" stroke="{RED}" stroke-width="3" fill="none" stroke-linecap="round"/>')
ELF = (f'<path d="M-9.6 -25.6C-9 -33 -4 -38.6 2 -41C6.6 -42.6 10.6 -40.6 12.6 -37C9.6 -37.6 8 -36.6 7.6 -35C9 -32 9.8 -29 9.8 -25.6Z" '
       f'fill="{TEAL[3]}"/>'
       f'<circle cx="13" cy="-36" r="2.2" fill="{BRASS}"/>'
       f'<path d="M-10.4 -27.4C-4 -24.4 4 -24.4 10.4 -27.4" stroke="{RED}" stroke-width="4" fill="none" stroke-linecap="round"/>')


# ---- the sleigh --------------------------------------------------------------------------

SLEIGH = "#33565a"  # lighter than the sky and darker than the moon
DEER = ("M-7 -2C-7 -5 -3 -5.6 1 -5.4L4 -9.4L3 -12.4M4 -9.4L6.4 -12M4 -9.6L8 -8.2L5 -6.4C5 -3.4 3 -2 1 -1.8"
        "C-2 -1.4 -5 -1 -7 -2M-6 -2L-9.4 2.4M-4.4 -2L-6.6 3M2 -2.4L6 1M1 -2L3.4 2.6")


def sleigh(moon):
    """Rises from behind the mountains, passes the moon and gets smaller. Returns the drawing and its movement."""
    x, y = moon
    seat = "M-13 -9C-12 -3 -9 0 -4 0H7C11 0 13 -3 13 -7C9 -7 8 -4 4 -4C0 -4 -2 -6 -3 -10C-7 -12 -11 -12 -13 -9Z"
    team = "".join(f'<path d="{DEER}" transform="translate({30 + 19 * k} {-3 * (k % 2)})"/>' for k in range(3))
    drawing = (f'<g class="sleigh"><g fill="none" stroke="{BRASS2}" stroke-opacity=".55" stroke-width="1.4" stroke-linecap="round">'
               f'<path d="M-18 3h0M-27 7h0M-35 6h0M-46 11h0M-58 12h0"/></g>'
               f'<g fill="{SLEIGH}" stroke="{SLEIGH}" stroke-linecap="round" stroke-linejoin="round">{team}<path d="M14 -4L78 -7" '
               f'stroke-width=".7" fill="none"/>'
               f'<path d="{seat}M-14 4H10C14 4 16 2 16 -1" fill="none"/><path d="{seat}"/><circle cx="1" cy="-9" r="3.6"/></g>'
               '<g fill="#ff6d59"><circle cx="76.6" cy="-8" r="6" fill-opacity=".3"/><circle cx="76.6" cy="-8" r="2.1"/></g></g>')

    def place(right, down, turn, size):
        return f"transform:translate({number(x + right)}px,{number(y + down)}px) rotate({turn}deg) scale({size})"
    over = place(-26, 5, -9, 0.6)
    moving = (f".sleigh{{{over};animation:sleigh 41s linear 2s infinite}}@keyframes sleigh{{0%{{{place(-330, 118, -24, 0.95)};opacity:0}}"
              f"5%{{opacity:1}}17%{{{place(-150, 42, -17, 0.78)}}}28%{{{over};opacity:1}}36%,100%{{{place(62, -12, -7, 0.42)};opacity:0}}}}")
    return drawing, moving
