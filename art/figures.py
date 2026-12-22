"""How the penguins look: two that fight and a chick that watches.

They are built from round shapes, turned a little towards the viewer, and drawn looking to the
right. The light comes from the moon, above and in front of them, and falls over coat and face
alike, so that both are one surface.
"""

from .canvas import BRASS, BRASS2, TEAL
from .letters import number

COAT, SHEEN = "#0c2027", "#2b5b64"
SNOWY, SHADOW = "#ffffff", "#bcd3d1"
ORANGE, ORANGE2, CORAL = "#f0a552", "#c8792f", "#ea7d6b"
EYE = "#0a191e"

TORSO = "M0 -58C17 -58 31 -45 31 -27C31 -9 18 -2 0 -2C-18 -2 -31 -9 -31 -27C-31 -45 -17 -58 0 -58Z"
BELLY = "M8 -52C22 -52 28.6 -41 28.6 -28C28.6 -12 19 -4.8 5 -4.8C-10 -4.8 -19.4 -12 -19.4 -27C-19.4 -41 -7 -52 8 -52Z"
HEAD = "M3 -91C20 -91 31 -80 31 -65C31 -51 20 -42 4 -42C-14 -42 -25 -51 -25 -65C-25 -80 -14 -91 3 -91Z"
FACE = ("M10.6 -77.4C9.6 -78.4 8.6 -80 6 -81.4C-3 -86 -12.8 -80.4 -14.4 -69.6C-15.2 -64.4 -15.4 -61 -17.2 -57.4L-13.2 -57.8"
        "C-13.2 -55 -13.8 -52.8 -15 -50.4L-9.8 -51.4C-7.4 -47.8 -4 -45.6 0 -44.2C4 -42.6 9 -42.3 13 -42.9"
        "C24 -45 31.2 -54.6 31 -65.6C30.4 -76.6 22.4 -84.6 15 -81.4C12.8 -80.4 11.6 -78.4 10.6 -77.4Z")
FLIPPER = "M-5.4 -2.6C-8.4 6 -8 20 -2.4 29.6C-.4 32.8 3.4 31.8 4.8 27.6C8 18.4 7.6 6 5.4 -2.6C3.4 -7.8 -3.4 -7.8 -5.4 -2.6Z"
FOOT = "M-9 0C-10 -5 -5 -7 0 -7C6 -7 12 -5 12 -1.4C12 1 9 1.4 6 1.4H-6C-8 1.4 -9 1 -9 0Z"


def ball(name, x, y, radius, *stops):
    """A round light: colour, opacity and position of each step from the middle to the edge."""
    steps = "".join(f'<stop offset="{at}" stop-color="{colour}"{f""" stop-opacity="{seen}" """.rstrip() if seen < 1 else ""}/>'
                    for at, colour, seen in stops)
    return f'<radialGradient id="{name}" gradientUnits="userSpaceOnUse" cx="{x}" cy="{y}" r="{radius}">{steps}</radialGradient>'


GRADIENTS = (
    ball("coat", 16, -84, 80, (0, "#3a6b75", 1), (.22, "#1f444e", 1), (.7, "#0c2027", 1))
    + ball("belly", 13, -37, 38, (0, "#ffffff", 1), (.5, "#f3f8f6", 1), (.8, "#cfe0dd", 1), (1, "#9dbbba", 1))
    + ball("face", 16, -70, 36, (0, "#ffffff", 1), (.5, "#f6faf8", 1), (.8, "#d3e3e0", 1), (1, "#a3bfbe", 1))
    + ball("pale", 2, -22, 13, (0, "#ffffff", 1), (.6, "#eef5f2", 1), (1, "#bcd2cf", 1))
    + ball("down", 4, -26, 32, (0, "#d3e0df", 1), (.5, "#9fb8b8", 1), (1, "#5c7a7e", 1))
    + ball("chin", 0, 0, 1, (0, "#2a5259", .6), (.5, "#2a5259", .3), (1, "#2a5259", 0))
    + ball("blush", 0, 0, 1, (0, CORAL, .6), (.45, CORAL, .38), (1, CORAL, 0))
    + f'<linearGradient id="scarf" x2="0" y2="1"><stop stop-color="#8a6c3c"/><stop offset=".45" stop-color="{BRASS}"/>'
      f'<stop offset="1" stop-color="{BRASS2}"/></linearGradient>'
      f'<linearGradient id="knit" x2=".6" y2="1"><stop stop-color="{TEAL[4]}"/><stop offset=".5" stop-color="{TEAL[3]}"/>'
      f'<stop offset="1" stop-color="{TEAL[1]}"/></linearGradient>'
      '<linearGradient id="wool" x2="0" y2="1"><stop offset=".45" stop-color="#f4f8f6"/><stop offset="1" stop-color="#b9cfcc"/>'
      '</linearGradient>'
      '<linearGradient id="rim" gradientUnits="userSpaceOnUse" x1="-32" x2="-11"><stop stop-color="#5b9aa3" stop-opacity=".6"/>'
      '<stop offset="1" stop-color="#5b9aa3" stop-opacity="0"/></linearGradient>'
      '<linearGradient id="wing"><stop stop-color="#0b1c22"/><stop offset=".62" stop-color="#17363f"/>'
      '<stop offset="1" stop-color="#2d5a64"/></linearGradient>'
      '<linearGradient id="beak" gradientUnits="userSpaceOnUse" x1="11" y1="-64" x2="13.4" y2="-56"><stop stop-color="#ffca86"/>'
      f'<stop offset=".6" stop-color="{ORANGE}"/><stop offset="1" stop-color="{ORANGE2}"/></linearGradient>')


def eyes(blink):
    """The near one is larger than the far one. Both carry the light of the moon."""
    def eye(x, wide, tall):
        return (f'<g transform="translate({x} 0) scale({wide} {tall})"><circle r="5.2" fill="{EYE}"/>'
                f'<circle cy="2.2" r="2.8" fill="#4a828a" '
                f'fill-opacity=".6"/><circle cx="1.7" cy="-1.9" r="1.9" fill="#fff"/>'
                f'<circle cx="-1.7" cy="1.8" r=".85" fill="#fff" fill-opacity=".9"/></g>')
    return f'<g transform="translate(0 -64)"><g class="{blink}">{eye(-.6, 1, 1.14)}{eye(21.8, .78, 1.1)}</g></g>'


UPPER = ('<path d="M6.2 -58.6C7 -62.8 11.2 -64.6 14.4 -63C17.4 -61.6 19.8 -59.2 20.2 -57.2C15.8 -55.9 9.8 -56.1 6.2 -58.6Z" '
         'fill="url(#beak)"/>')
SHUT = (f'<path d="M7.8 -57.6C10.6 -56.2 15 -56 17.8 -56.4C16.2 -53.9 13.4 -52.7 11.4 -53C9.4 -53.4 8.2 -55.4 7.8 -57.6Z" '
        f'fill="{ORANGE2}"/>{UPPER}')
OPEN = (f'<path d="M7.4 -58.2C7.8 -51.8 10.2 -48.6 12.8 -48.8C15.8 -49.2 18 -52.6 18.8 -56.8C14.6 -55.8 10.6 -56.2 7.4 -58.2Z" '
        f'fill="#7a2c2a" '
        f'stroke="{ORANGE2}" stroke-width="1.5" stroke-linejoin="round"/>'
        f'<path d="M10 -51.4C11.2 -53.4 14.6 -53.4 15.8 -51.8C14.6 -49.9 11.6 -49.3 10 -51.4Z" '
        f'fill="{CORAL}"/>{UPPER}')


def looks(blink):
    """Every expression, by name."""
    line = f'stroke="{EYE}" stroke-width="2.7" fill="none" stroke-linecap="round" stroke-linejoin="round"'
    return {
        "calm": eyes(blink) + SHUT,
        "tight": f'<path d="M-5 -65.4Q-.4 -61.4 4.2 -65.4M17.8 -65.4Q21.8 -61.6 25.4 -65.4" {line}/>{SHUT}',
        "happy": f'<path d="M-5.2 -62.4Q-.4 -70 4.4 -62.4M17.6 -62.4Q21.8 -69.8 25.6 -62.4" {line}/>{OPEN}',
        "hurt": f'<path d="M-4.4 -69L2.8 -65L-4.4 -61M25.6 -69L19 -65L25.6 -61" {line}/>{OPEN}',
        "out": f'<path d="M-4 -68.6l7.2 7.2m0 -7.2l-7.2 7.2M18.4 -68.4l6.6 6.8m0 -6.8l-6.6 6.8" {line}/>{SHUT}',
    }


EDGE = 'stroke="#86a6a8" stroke-width="1.7" paint-order="stroke"'  # feathers have no sharp edge


def spot(light, x, y, wide, tall, seen=1):
    faint = f' fill-opacity="{seen}"' if seen < 1 else ""
    return f'<circle r="1" transform="translate({x} {y}) scale({wide} {tall})" fill="url(#{light})"{faint}/>'


def torso():
    return (f'<path d="{TORSO}" fill="url(#coat)"/><path d="{TORSO}" fill="url(#rim)"/><path d="{BELLY}" fill="url(#belly)" {EDGE}/>'
            f'{spot("chin", 5, -43, 30, 13)}')


def head(face):
    return (f'<path d="{HEAD}" fill="url(#coat)"/><path d="{HEAD}" fill="url(#rim)"/><path d="{FACE}" fill="url(#face)" {EDGE}/>'
            f'{spot("blush", -7, -54.6, 7, 4.8)}{spot("blush", 25, -54.6, 4.6, 4.4)}{spot("chin", 13, -51.6, 9, 3.6, .5)}{face}')


def flipper(name, x, y, turn, extra=""):
    """An arm that turns at the shoulder."""
    return (f'<g transform="translate({x} {y}) rotate({turn})"><g class="{name}">{extra}'
            f'<path d="{FLIPPER}" fill="url(#wing)" stroke="{SHEEN}" stroke-width=".9"/></g></g>')


SPLASH = (f'<g fill="{SNOWY}" stroke="{SHADOW}" stroke-width=".9">'
          f'<path d="M14 -75C20 -78 26.6 -73 26 -67C30.6 -63 28 -54.6 22 -55C18.4 -49.4 11 -51 10 -56'
          'C3.6 -56.6 2 -63.6 6 -66.6C4.6 -72 9 -76 14 -75Z"/><circle cx="-3" cy="-51" r="2.6"/><circle cx="25" cy="-47" r="2.2"/>'
          '<circle cx="12" cy="-45" r="1.7"/></g>')

# ---- clothes: what is behind the body, around the neck, and on the head ------------------

TAIL = (f'<g transform="translate(-23 -45)"><g class="tail">'
        f'<path d="M4 -7C-6 -4 -14 2 -21 12C-23 15 -22 18 -19 19L-12 22C-8 12 0 6 8 4Z" fill="{BRASS2}"/>'
        f'<path d="M-19.4 11L-10.4 16.4" stroke="{BRASS}" stroke-width="2.6"/></g></g>')
SCARF = ('<path d="M-25.6 -53C-29.4 -50 -30 -44.4 -26.8 -41.6C-14 -31.4 16.4 -30.8 29.6 -41C32.8 -44 32.4 -50 28.6 -53Z" '
         'fill="url(#scarf)"/>'
         f'<path d="M-20.6 -37.8L-18 -46M-7.6 -33.6L-6.6 -43M6.4 -33.4V-43M20 -36.4L18 -46" stroke="{BRASS2}" stroke-width="2.6"/>')
BRIM = ('<path d="M-21 -88.4C-9 -81.8 17 -81.8 29 -88.4C33 -86 32.6 -80 29 -78.4C17 -72.6 -9 -72.6 -21 -78.4C-24.8 -80 -25 -86 -21 -88.4Z" '
        'fill="url(#wool)"/>')
CREST = '<path d="M1 -89C-1 -95 2 -99 6 -100C4 -97 5 -95 7 -94C8 -97 11 -98.6 14 -98C10 -95.6 9.4 -92 9 -89Z" fill="#23505b"/>'
BOBBLE = (f'<circle cx="4" cy="-111" r="6.6" fill="url(#wool)"/>'
          f'<path d="M-19.6 -83.6C-19.6 -99 -9.6 -108.4 4 -108.4C17.6 -108.4 27.6 -99 27.6 -83.6C16 -77 -8 -77 -19.6 -83.6Z" '
          f'fill="url(#knit)"/>'
          f'<path d="M-8.6 -80.6C-9.4 -91 -6.4 -101 -1.6 -107.6M4 -79.4V-108M16.6 -80.6C17.4 -91 14.4 -101 9.6 -107.6" stroke="{TEAL[1]}" '
          f'stroke-opacity=".8" stroke-width="1.8" fill="none"/>'
          f'{BRIM}')


def chick(hat=""):
    """Small, round and still in its grey down. The face moves less than the eyes, so the head seems to turn."""
    head = "M0 -31C8.4 -31 13.4 -25.6 13.4 -19C13.4 -12.4 7.8 -8.4 0 -8.4C-7.8 -8.4 -13.4 -12.4 -13.4 -19C-13.4 -25.6 -8.4 -31 0 -31Z"
    face = "M0 -25.4C-2 -28.8 -8.8 -28 -9.8 -21.4C-10.6 -15.4 -6 -10.6 0 -10.2C6 -10.6 10.6 -15.4 9.8 -21.4C8.8 -28 2 -28.8 0 -25.4Z"
    eye = "".join(f'<circle cx="{x}" r="2.5" fill="{EYE}"/>'
                  f'<circle cx="{number(x + .8)}" cy="-.9" r=".95" fill="#fff"/>' for x in (-4.7, 4.7))
    return (f'<path d="M-7 1.2a4 2 0 0 0 5 0M2 1.2a4 2 0 0 0 5 0" stroke="{ORANGE}" stroke-width="2.6" fill="none" stroke-linecap="round"/>'
            '<path d="M-12.6 -11C-18 -8.6 -18.6 -3.4 -15.6 -1.4C-12.4 -2.6 -11 -7 -12.6 -11Z'
            'M12.6 -11C18 -8.6 18.6 -3.4 15.6 -1.4C12.4 -2.6 11 -7 12.6 -11Z" fill="#7f9c9e"/>'
            '<path d="M0 -15C10 -15 15 -10 14.6 -5C14 .6 7 1.6 0 1.6C-7 1.6 -14 .6 -14.6 -5C-15 -10 -10 -15 0 -15Z" fill="url(#down)"/>'
            f'<path d="{head}" fill="#1c3e48"/><g class="cp"><path d="{face}" fill="url(#pale)" {EDGE}/></g>'
            f'<g class="cg">{spot("blush", -7.2, -14.4, 2.9, 2.1)}{spot("blush", 7.2, -14.4, 2.9, 2.1)}<g transform="translate(0 -18.6)">'
            f'<g class="cb">{eye}</g></g>'
            f'<path d="M-2.5 -15.2C-1.2 -16.9 1.2 -16.9 2.5 -15.2C1.6 -13.2 .7 -12.5 0 -12.5C-.7 -12.5 -1.6 -13.2 -2.5 -15.2Z" '
            f'fill="{ORANGE}"/></g>{hat}')
