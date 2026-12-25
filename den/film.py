"""Puts the room, the hunter and the monitor on one timeline."""
from .cat import cat
from .clock import *
from .cutin import cut_in
from .hunter import hunter
from .pen import HEIGHT, WIDTH, about, group, tag
from .room import EYE_X, EYE_Y, SCREEN, before_glass, behind_glass, monitor, openings
from .scenes import hunt, world

STORY = 'Bug Hunter. A night room with rain at the window. Someone with white hair watches a red beetle run over a contribution board on the monitor.'
CLOSE = WIDTH / SCREEN[2]
PIVOT = tuple((size / 2 - CLOSE * eye) / (1 - CLOSE) for size, eye in ((WIDTH, EYE_X), (HEIGHT, EYE_Y)))


def zoom(t):
    """How much larger the room is than at first. At CLOSE the glass fills the picture."""
    creep = 1 + .05 * between(t, 0, DIVE + .4)
    return creep * (CLOSE / 1.05) ** between(t, DIVE, INSIDE) * CLOSE ** -between(t, LEAVE, HOME)


def nearer(t):
    """The hunter sits closer to us than the monitor and leaves the picture sooner."""
    s = zoom(t)
    return 1 / (1 - (1 - 1 / s) / .70) / s


def svg(*parts):
    return tag('svg', *parts, xmlns='http://www.w3.org/2000/svg', viewBox=f'0 0 {WIDTH} {HEIGHT}', role='img', aria_label=STORY)


def still_room(days, weeks):
    return ''.join([*behind_glass(days, False, cat(False)), monitor(hunt(weeks, False)), *before_glass(False), hunter(False)])


def film(days, weeks):
    clock = group(tag('animate', id='loop', attributeName='opacity', values='1;1', begin='0s;loop.end', dur=seconds(LOOP)))
    outside = visible((0, INSIDE + .05), (LEAVE - .05, LOOP))
    room = [group(outside, *behind_glass(days, True, cat(True))), monitor(world(weeks)), group(outside, *before_glass(True))]
    figure = about((EYE_X, EYE_Y), followed('scale', lambda t: (nearer(t),), .0008, digits=4), group(outside, hunter(True)))
    return clock + about(PIVOT, followed('scale', lambda t: (zoom(t),), .0008, digits=4), *room, figure) + cut_in()


def still_picture(days, weeks):
    return svg(openings(), still_room(days, weeks))


def moving_picture(days, weeks):
    return svg(openings(), film(days, weeks))
