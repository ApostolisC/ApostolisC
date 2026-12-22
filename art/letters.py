"""Letters drawn as single strokes, the way a dial maker engraves them.

Each glyph is a centre line on a grid where capitals run from y=0 (top) to
y=100 (baseline) and small letters start at y=30. Text becomes plain SVG paths,
so the images carry no fonts and make no outside requests.
"""

import re

STEM, ROUND, SLANT, OPEN = 16, 12, 7, 9  # space to leave beside each kind of edge


def _dot(x, y, half=2.5):
    """Dots are a little wider than the stems, because a dot of one stem fades away at small sizes."""
    return f"M{x - half} {y - half}H{x + half}V{y + half}H{x - half}Z"


# character: (width, space on the left, space on the right, centre line)
GLYPHS = {
    "A": (62, SLANT, SLANT, "M0 100L31 0L62 100M11 65H51"),
    "B": (58, STEM, ROUND, "M0 46H32A27 27 0 0 1 32 100H0V0H29A23 23 0 0 1 29 46"),
    "C": (58, ROUND, OPEN, "M57 21.5A29 29 0 0 0 0 29V71A29 29 0 0 0 57 78.5"),
    "D": (58, STEM, ROUND, "M0 0V100H24A34 34 0 0 0 58 66V34A34 34 0 0 0 24 0Z"),
    "E": (48, STEM, OPEN, "M48 0H0V100H48M0 48H41"),
    "F": (46, STEM, OPEN, "M46 0H0V100M0 50H39"),
    "G": (58, ROUND, STEM, "M57 21.5A29 29 0 0 0 0 29V71A29 29 0 0 0 58 71V55H34"),
    "H": (58, STEM, STEM, "M0 0V100M58 0V100M0 48H58"),
    "I": (0, STEM, STEM, "M0 0V100"),
    "J": (40, OPEN, STEM, "M40 0V74A26 26 0 0 1 14 100H0"),
    "K": (56, STEM, SLANT, "M0 0V100M53 0L0 63M19 41L56 100"),
    "L": (46, STEM, OPEN, "M0 0V100H46"),
    "M": (72, STEM, STEM, "M0 100V0L36 64L72 0V100"),
    "N": (58, STEM, STEM, "M0 100V0L58 100V0"),
    "O": (58, ROUND, ROUND, "M0 29A29 29 0 0 1 58 29V71A29 29 0 0 1 0 71Z"),
    "P": (57, STEM, ROUND, "M0 100V0H30A27 27 0 0 1 30 54H0"),
    "Q": (58, ROUND, ROUND, "M0 29A29 29 0 0 1 58 29V71A29 29 0 0 1 0 71ZM35 74L60 104"),
    "R": (57, STEM, SLANT, "M0 100V0H30A27 27 0 0 1 30 54H0M31 54L57 100"),
    "S": (56, ROUND, ROUND, "M54 20C50 7 41 0 28 0C12 0 2 10 2 25C2 40 13 45 28 49C45 53 56 59 56 75C56 90 45 100 28 100C13 100 3 92 0 78"),
    "T": (60, SLANT, SLANT, "M0 0H60M30 0V100"),
    "U": (58, STEM, STEM, "M0 0V71A29 29 0 0 0 58 71V0"),
    "V": (60, SLANT, SLANT, "M0 0L30 100L60 0"),
    "W": (86, SLANT, SLANT, "M0 0L21 100L43 20L65 100L86 0"),
    "X": (58, SLANT, SLANT, "M0 0L58 100M58 0L0 100"),
    "Y": (60, SLANT, SLANT, "M0 0L30 53L60 0M30 53V100"),
    "Z": (56, OPEN, OPEN, "M1 0H55L0 100H56"),
    "a": (46, ROUND, STEM, "M4 45C7 35 14 30 24 30C38 30 46 37 46 50V100M46 60H23C9 60 0 67 0 80C0 92 9 100 21 100C34 100 44 93 46 80"),
    "b": (50, STEM, ROUND, "M0 0V100M0 55A25 25 0 0 1 50 55V75A25 25 0 0 1 0 75"),
    "c": (47, ROUND, OPEN, "M47 43A25 25 0 0 0 0 55V75A25 25 0 0 0 47 87"),
    "d": (50, ROUND, STEM, "M50 0V100M50 55A25 25 0 0 0 0 55V75A25 25 0 0 0 50 75"),
    "e": (50, ROUND, ROUND, "M0 65H50V55A25 25 0 0 0 0 55V75A25 25 0 0 0 46 88.5"),
    "f": (32, OPEN, 5, "M32 0H29A16 16 0 0 0 13 16V100M0 32H29"),
    "g": (50, ROUND, STEM, "M50 55A25 25 0 0 0 0 55V73A25 25 0 0 0 50 73M50 30V105A25 25 0 0 1 25 130C16 130 9 127 4 121"),
    "h": (50, STEM, STEM, "M0 0V100M0 55A25 25 0 0 1 50 55V100"),
    "i": (0, STEM, STEM, "M0 30V100" + _dot(0, 7)),
    "j": (12, 4, STEM, "M12 30V114A16 16 0 0 1 -4 130" + _dot(12, 7)),
    "k": (46, STEM, SLANT, "M0 0V100M43 30L0 74M16 58L46 100"),
    "l": (13, STEM, 7, "M0 0V87A13 13 0 0 0 13 100"),
    "m": (82, STEM, STEM, "M0 30V100M0 51A20.5 20.5 0 0 1 41 51V100M41 51A20.5 20.5 0 0 1 82 51V100"),
    "n": (50, STEM, STEM, "M0 30V100M0 55A25 25 0 0 1 50 55V100"),
    "o": (50, ROUND, ROUND, "M0 55A25 25 0 0 1 50 55V75A25 25 0 0 1 0 75Z"),
    "p": (50, STEM, ROUND, "M0 30V130M0 55A25 25 0 0 1 50 55V75A25 25 0 0 1 0 75"),
    "q": (50, ROUND, STEM, "M50 30V130M50 55A25 25 0 0 0 0 55V75A25 25 0 0 0 50 75"),
    "r": (31, STEM, 4, "M0 30V100M0 54A24 24 0 0 1 24 30H31"),
    "s": (44, ROUND, ROUND, "M42 45C39 35 32 30 22 30C10 30 2 37 2 47C2 58 11 61 22 64C35 67 44 71 44 82C44 93 35 100 22 100C10 100 3 95 0 85"),
    "t": (31, OPEN, OPEN, "M13 8V84A16 16 0 0 0 29 100H31M0 32H30"),
    "u": (50, STEM, STEM, "M0 30V75A25 25 0 0 0 50 75M50 30V100"),
    "v": (50, SLANT, SLANT, "M0 30L25 100L50 30"),
    "w": (72, SLANT, SLANT, "M0 30L18 100L36 42L54 100L72 30"),
    "x": (46, SLANT, SLANT, "M0 30L46 100M46 30L0 100"),
    "y": (52, SLANT, SLANT, "M0 30L27 99M52 30L23 113C18 125 12 130 1 130"),
    "z": (44, OPEN, OPEN, "M1 30H43L0 100H44"),
    "0": (54, 13, 13, "M0 27A27 27 0 0 1 54 27V73A27 27 0 0 1 0 73Z"),
    "1": (54, 13, 13, "M12 20L34 0V100"),
    "2": (54, 13, 13, "M2 24C4 9 13 0 27 0C43 0 53 10 53 26C53 38 46 47 38 56L0 100H54"),
    "3": (54, 13, 13, "M3 18C7 6 15 0 27 0C41 0 51 9 51 23C51 37 41 46 27 46H20M27 46C43 46 54 56 54 73C54 90 43 100 27 100C13 100 3 92 0 79"),
    "4": (54, 13, 13, "M31 0L0 73H54M39 45V100"),
    "5": (54, 13, 13, "M49 0H9L4 47C10 41 18 38 27 38C43 38 54 50 54 68C54 88 43 100 27 100C13 100 4 93 0 81"),
    "6": (54, 13, 13, "M40 0L4 58.9A27 27 0 1 0 27 46A27 27 0 0 0 4 58.9"),
    "7": (54, 13, 13, "M0 0H54L17 100"),
    "8": (54, 13, 13, "M27 0A23 23 0 0 1 27 46A23 23 0 0 1 27 0ZM27 46A27 27 0 0 1 27 100A27 27 0 0 1 27 46Z"),
    "9": (54, 13, 13, "M14 100L50 41.1A27 27 0 1 0 27 54A27 27 0 0 0 50 41.1"),
    ".": (0, 13, 13, _dot(0, 97.5)),
    ",": (6, 9, 11, "M6 98L0 117"),
    ":": (0, 14, 14, _dot(0, 48) + _dot(0, 97.5)),
    ";": (6, 9, 11, _dot(6, 48) + "M6 98L0 117"),
    "!": (0, 15, 15, "M0 0V68" + _dot(0, 97.5)),
    "?": (46, 10, 10, "M0 22C3 8 11 0 24 0C38 0 46 9 46 22C46 41 23 43 23 68" + _dot(23, 97.5)),
    "'": (0, 11, 11, "M0 0V20"),
    '"': (16, 11, 11, "M0 0V20M16 0V20"),
    "-": (28, 11, 11, "M0 63H28"),
    "+": (44, 11, 11, "M0 63H44M22 41V85"),
    "=": (44, 11, 11, "M0 52H44M0 74H44"),
    "/": (38, 6, 6, "M38 -6L0 108"),
    "%": (78, 10, 10, "M62 0L16 100M0 18A15 15 0 0 1 30 18V24A15 15 0 0 1 0 24ZM48 76A15 15 0 0 1 78 76V82A15 15 0 0 1 48 82Z"),
    "(": (18, 13, 7, "M18 -10C-6 22 -6 88 18 120"),
    ")": (18, 7, 13, "M0 -10C24 22 24 88 0 120"),
    "&": (64, 11, 7, "M64 100L14 32C8 22 11 0 29 0C45 0 50 22 36 33L16 47C-7 63 -2 100 25 100C45 100 58 84 60 58"),
    "#": (58, 9, 9, "M20 0L10 100M48 0L38 100M4 32H58M0 68H54"),
    "_": (50, 4, 4, "M0 108H50"),
    "@": (84, 12, 12, "M60 42V62C60 78 84 76 84 50A42 42 0 1 0 60 88M60 52A18 18 0 1 0 60 53"),
    " ": (0, 17, 17, ""),
}

KERN = {"To": -13, "Te": -13, "Ta": -13, "Tr": -9, "AT": -14, "TA": -14, "AV": -11, "VA": -11,
        "Ve": -7, "Va": -8, "Vo": -7, "LT": -13, "Yo": -11, "Ye": -11, "P.": -13, "y,": -7, "y.": -7,
        "r.": -9, "r,": -9, "v.": -7, "f.": -6, "11": -10}

_TOKEN = re.compile(r"[MLHVCAZ]|-?\d+(?:\.\d+)?")
_SIZE = {"M": 2, "L": 2, "H": 1, "V": 1, "C": 6, "A": 7, "Z": 0}


def number(value, digits=2):
    text = f"{value:.{digits}f}".rstrip("0").rstrip(".") if digits else f"{value:.0f}"
    return "0" if text in ("-0", "") else text


def _place(path, x, y, scale, digits):
    """Move and scale one centre line."""
    out, tokens, i = [], _TOKEN.findall(path), 0
    while i < len(tokens):
        command = tokens[i]
        values = [float(v) for v in tokens[i + 1:i + 1 + _SIZE[command]]]
        i += 1 + _SIZE[command]
        if command == "H":
            values = [x + values[0] * scale]
        elif command == "V":
            values = [y + values[0] * scale]
        elif command == "A":
            r = number(values[0] * scale, digits)
            out.append(f"A{r} {r} 0 {int(values[3])} {int(values[4])} "
                       f"{number(x + values[5] * scale, digits)} {number(y + values[6] * scale, digits)}")
            continue
        else:
            values = [(x if n % 2 == 0 else y) + v * scale for n, v in enumerate(values)]
        out.append(command + " ".join(number(v, digits) for v in values))
    return "".join(out)


def known(text):
    """Keep only what these letters can draw."""
    swaps = {"\u2019": "'", "\u2018": "'", "\u201c": '"', "\u201d": '"', "\u2013": "-", "\u2014": ",", "\u2026": "...", "\u00a0": " "}
    return "".join(c for c in "".join(swaps.get(c, c) for c in text) if c in GLYPHS)


def measure(text, height, tracking=0.0):
    """Width of a line of text, in pixels, for capitals of the given height."""
    total = 0.0
    for i, c in enumerate(text):
        width, left, right, _ = GLYPHS[c]
        total += left + width + right + tracking + KERN.get(text[i:i + 2], 0)
    if text:  # the outer space of the first and last letters is not part of the line
        total -= GLYPHS[text[0]][1] + GLYPHS[text[-1]][2] + tracking
    return total * height / 100


def letters(text, x, baseline, height, anchor="start", tracking=0.0, digits=2):
    """Path data for each character of a line. `height` is the height of the capitals."""
    scale = height / 100
    if anchor != "start":
        x -= measure(text, height, tracking) * (0.5 if anchor == "middle" else 1)
    pen = x / scale - (GLYPHS[text[0]][1] if text else 0)
    for i, c in enumerate(text):
        width, left, right, path = GLYPHS[c]
        yield _place(path, (pen + left) * scale, baseline - height, scale, digits) if path else ""
        pen += left + width + right + tracking + KERN.get(text[i:i + 2], 0)


def write(text, x, baseline, height, anchor="start", tracking=0.0, digits=2):
    return "".join(letters(text, x, baseline, height, anchor, tracking, digits))


def fit(text, height, width):
    """As much of a text as fits, cut at the end of a sentence or clause if there is one."""
    if measure(text, height) <= width:
        return text
    words = text.split(" ")
    while len(words) > 1 and measure(" ".join(words), height) > width:
        words.pop()
    short = " ".join(words)
    for mark in (". ", ", "):
        cut = short.rfind(mark)
        if cut > len(short) * 0.45:
            return short[:cut] + "."
    return short.rstrip(",;:. ") + "..."


def wrap(text, height, width):
    lines, line = [], ""
    for word in text.split():
        longer = f"{line} {word}".strip()
        if line and measure(longer, height) > width:
            lines.append(line)
            longer = word
        line = longer
    return [*lines, line] if line else lines


def centred(char, cx, cy, height, digits=2):
    """Path data for one character centred on a point, for the wheels."""
    width, _, _, path = GLYPHS[char]
    scale = height / 100
    if char == "1":  # its stem sits right of centre
        cx -= 4 * scale
    return _place(path, cx - width * scale / 2, cy - height / 2, scale, digits)
