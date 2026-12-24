"""One loop of the film and the small animations that repeat inside it."""
import numpy as np

from beetle.motion import ease
from beetle.svg import keyframes

from .pen import short, tag

LOOP = 16

TYPING, FOUND = (.5, 2.5), 3.1            # the command is typed, the hunt has a result
CUT_IN, CUT_OUT = 4.3, 6.05               # the hunter looks up
DIVE, INSIDE = 6., 7.4                    # through the glass
LOCKED, IMPACT = 9.5, 10.4                # the target frame closes, the net falls
TITLE, LEAVE, HOME = 10.6, 14.2, 15.7     # the name, and back into the room
SWITCH = 15.3                             # the monitor shows the hunt again

FOREVER = dict(repeatCount='indefinite')


def seconds(value):
    return f'{short(value, 3)}s'


def keyed(attribute, frames, kind=None, mode=None, length=LOOP):
    """Values at given seconds. Outside of them the first and the last value stay."""
    frames = {0: next(iter(frames.values())), **frames, length: list(frames.values())[-1]}
    return tag('animateTransform' if kind else 'animate', attributeName=attribute, type=kind, calcMode=mode,
               values=';'.join(map(str, frames.values())), keyTimes=';'.join(short(at / length, 5) for at in frames), dur=seconds(length), **FOREVER)


def steps(attribute, frames, **more):
    """Like keyed, but every value stays until the next one, as in drawings on paper."""
    frames = {0: next(iter(frames.values())), **frames}
    length = more.pop('length', LOOP)
    kind = more.pop('kind', None)
    return tag('animateTransform' if kind else 'animate', attributeName=attribute, type=kind, calcMode='discrete',
               values=';'.join(map(str, frames.values())), keyTimes=';'.join(short(at / length, 5) for at in frames), dur=seconds(length), **FOREVER)


def visible(*spans):
    """Shows a group from one second to another. Give the group display='none' if it is not there at first."""
    frames = {0: 'none'}
    for start, end in spans:
        frames[start] = 'inline'
        if end < LOOP:
            frames[end] = 'none'
    return steps('display', frames)


def swinging(kind, values, length, attribute='transform'):
    """A short movement that repeats evenly, with soft turning points."""
    n = len(values) - 1
    return tag('animateTransform', attributeName=attribute, type=kind, values=';'.join(map(str, values)), dur=seconds(length), calcMode='spline',
               keyTimes=';'.join(short(i / n, 4) for i in range(n + 1)), keySplines=';'.join(['.4 0 .6 1'] * n), **FOREVER)


def followed(kind, path, tolerance, digits=3, frames=60):
    """A transform that follows a function of time over the whole loop."""
    t = np.linspace(0, LOOP, LOOP * frames + 1)
    values = np.stack([np.broadcast_to(np.asarray(v, float), t.shape) for v in path(t)], -1)
    keep = keyframes(values / np.asarray(tolerance), 1)
    return tag('animateTransform', attributeName='transform', type=kind, dur=seconds(LOOP), **FOREVER,
               values=';'.join(' '.join(short(v, digits) for v in values[k]) for k in keep), keyTimes=';'.join(short(t[k] / LOOP, 5) for k in keep))


def between(t, start, end):
    return ease(start, end, t)


def glide(t, stations):
    """A smooth way through {second: values}, at rest at both ends."""
    at, points = np.array(list(stations)), np.array(list(stations.values()), float)
    slopes = np.zeros_like(points)
    slopes[1:-1] = (points[2:] - points[:-2]) / (at[2:] - at[:-2])[:, None]
    i = np.clip(np.searchsorted(at, t, 'right') - 1, 0, len(at) - 2)
    long = (at[i + 1] - at[i])[:, None]
    x = np.clip((t - at[i])[:, None] / long, 0, 1)
    return ((1 + 2 * x) * (1 - x) ** 2 * points[i] + x * (1 - x) ** 2 * long * slopes[i]
            + x * x * (3 - 2 * x) * points[i + 1] + x * x * (x - 1) * long * slopes[i + 1])
