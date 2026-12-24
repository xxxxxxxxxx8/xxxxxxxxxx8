"""Turns what a camera saw into SVG: one still moment, or every moment as an animated outline."""
import numpy as np

from beetle.svg import path

from .pen import fill, group, ink, short, tag

GRAIN = 2  # Outlines are written in half pixels, where whole numbers are fine enough.


def outline(shape, moment):
    return path(shape['at'][moment] * GRAIN, shape['sizes'], 'line' not in shape)


def solid_outline(shape, moment):
    """All loops turn the same way, so that overlapping parts of one silhouette do not cut holes into each other."""
    out, start = '', 0
    for size in shape['sizes']:
        loop = shape['at'][moment][start:start + size]
        x, y = loop.T
        out += path((loop if np.dot(x, np.roll(y, -1)) > np.dot(y, np.roll(x, -1)) else loop[::-1]) * GRAIN, [size], True)
        start += size
    return out


def look(shape):
    if 'line' in shape:
        return dict(fill='none', stroke=shape['colour'], stroke_width=short(shape['line'] * GRAIN), stroke_linecap='round', stroke_linejoin='round')
    seam = dict(stroke=shape['colour'], stroke_width=short(1.4 * GRAIN), stroke_linejoin='round') if shape.get('seam') else {}
    return dict(fill=shape['colour'], **seam, opacity=shape.get('opacity'))


def halved(*parts, **more):
    return group(*parts, transform=f'scale({short(1 / GRAIN)})', **more)


def still(shot, moment=0):
    """Neighbours of the same colour share one path."""
    runs = []
    for shape in shot.shapes:
        if shape['shown'][moment]:
            key = look(shape)
            if runs and runs[-1][0] == key:
                runs[-1][1] += outline(shape, moment)
            else:
                runs.append([key, outline(shape, moment)])
    return ''.join(tag('path', d=d, **key) for key, d in runs)


def poses(values, slack):
    """Drops every pose that a straight line between its neighbours already gives. Fast movement may be less exact."""
    x = values.reshape(len(values), -1)
    speed = np.abs(np.gradient(x, axis=0)).max(1) if len(x) > 1 else np.zeros(1)
    allowed, keep, todo = slack + .12 * speed, {0, len(x) - 1}, [(0, len(x) - 1)]
    while todo:
        a, b = todo.pop()
        if b - a > 1:
            part = ((np.arange(a + 1, b) - a) / (b - a))[:, None]
            miss = np.abs(x[a + 1:b] - (x[a] * (1 - part) + x[b] * part)).max(1) / allowed[a + 1:b]
            worst = a + 1 + int(miss.argmax())
            if miss.max() > 1:
                keep.add(worst)
                todo += [(a, worst), (worst, b)]
    return sorted(keep)


def track(attribute, moments, values, write, slack, **timing):
    """An animation that keeps only the poses it needs."""
    moments, values = np.asarray(moments, float), np.asarray(values, float)
    keep = poses(values, slack)
    texts = [write(values[k]) for k in keep]
    if len(set(texts)) == 1:
        return tag('set', attributeName=attribute, to=texts[0], **timing)
    share = (moments - moments[0]) / (moments[-1] - moments[0])
    times = ';'.join('1' if k == keep[-1] else short(share[k], 3) for k in keep)
    return tag('animate', attributeName=attribute, values=';'.join(texts), keyTimes=times, **timing)


def cycle(shape, moments, slack=.4):
    """A shape that repeats the same movement for ever."""
    motion = track('d', moments, shape['at'] * GRAIN, lambda p: path(p, shape['sizes'], 'line' not in shape), slack * GRAIN,
                   dur=f'{short(moments[-1] - moments[0], 3)}s', repeatCount='indefinite')
    return tag('path', motion, d=outline(shape, 0), **look(shape))


def spans(shown):
    edges = np.flatnonzero(np.diff(np.concatenate([[0], shown.astype(int), [0]])))
    return [(a, b - 1) for a, b in zip(edges[::2], edges[1::2])]


def once(shape, moments, slack=.6):
    """A shape that exists only while it is in view. Between those spans it has no outline, so nothing is painted."""
    parts = ''
    for a, b in spans(shape['shown']):
        last = min(b + 1, len(moments) - 1)
        if last - a < 2:
            continue
        parts += track('d', moments[a:last + 1], shape['at'][a:last + 1] * GRAIN, lambda p: path(p, shape['sizes'], 'line' not in shape), slack * GRAIN,
                       begin=f'loop.begin+{short(moments[a], 3)}s', dur=f'{short(moments[last] - moments[a], 3)}s')
    return tag('path', parts, **look(shape)) if parts else ''
