"""Puts the room, the hunter and the monitor on one timeline."""
import re

from .cat import cat
from .clock import *
from .cutin import cut_in
from .hunter import hunter
from .pen import HEIGHT, WIDTH, about, group, tag
from .room import EYE_X, EYE_Y, SCREEN, before_glass, behind_glass, monitor, openings
from .scenes import hunt, world

STORY = 'Bug Hunter. A night room with rain at the window. Someone with white hair watches a red beetle run over a contribution board on the monitor.'
CALM = '.calm{display:none}@media(prefers-reduced-motion:reduce){.calm{display:inline}.film{display:none}}'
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


def groups(text):
    """Every group with a name, as {name: (start, end)}, outer groups first."""
    found, waiting = {}, []
    for mark in re.finditer(r'<g\b[^>]*?(/?)>|</g>', text):
        if mark.group() == '</g>':
            name, start = waiting.pop()
            if name:
                found[name] = start, mark.end()
        elif not mark.group(1):
            waiting.append(((re.findall(r' id="(\w+)"', mark.group()) or [None])[0], mark.start()))
    return dict(sorted(found.items(), key=lambda item: item[1]))


def borrowed(still, film):
    """The still picture without everything that the film already draws in the same way."""
    there, out, at = groups(film), '', 0
    for name, (start, end) in groups(still).items():
        if start >= at and name in there and still[start:end] == film[slice(*there[name])]:
            out += still[at:start] + f'<use href="#{name}"/>'
            at = end
    return re.sub(r' id="\w+"', '', out + still[at:])


def still_picture(days, weeks):
    return svg(openings(), still_room(days, weeks))


def moving_picture(days, weeks):
    """The film, and the still room for everyone who has asked for less movement."""
    moving = film(days, weeks)
    return svg(tag('style', CALM), openings(), group(moving, class_='film'), group(borrowed(still_room(days, weeks), moving), class_='calm'))
