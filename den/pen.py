"""Shorthand for drawing by hand: lists of points go in, SVG comes out."""
import math
import random
import re

WIDTH, HEIGHT = 1600, 864


def read(text):
    """'10,20 30,40!' holds two points. The mark keeps a corner sharp, every other point is rounded."""
    if not isinstance(text, str):
        return [(*point[:2], len(point) > 2 and point[2]) for point in text]
    return [(float(x), float(y), bool(mark)) for x, y, mark in re.findall(r'(-?[\d.]+),(-?[\d.]+)(!?)', text)]


def place(text, at=(0, 0), size=1, turn=0, flip=False):
    wide, high = size if isinstance(size, tuple) else (size, size)
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    placed = []
    for x, y, sharp in read(text):
        x, y = (-x if flip else x) * wide, y * high
        placed.append((at[0] + x * c - y * s, at[1] + x * s + y * c, sharp))
    return placed


def mirrored(half):
    """Close an outline whose right half runs down from the axis x = 0 and back to it."""
    points = read(half)
    return points + [(-x, y, sharp) for x, y, sharp in reversed(points) if x]


def bends(points, closed):
    """A centripetal Catmull-Rom curve through the points, as cubic Bézier pieces."""
    n = len(points)

    def slope(i):
        x, y, sharp = points[i]
        if sharp or not closed and i in (0, n - 1):
            return None
        (xa, ya, _), (xb, yb, _) = points[i - 1], points[(i + 1) % n]
        before, after = math.dist((xa, ya), (x, y)) ** .5 or 1, math.dist((x, y), (xb, yb)) ** .5 or 1
        return [((v - a) / before - (b - a) / (before + after) + (b - v) / after, before, after)
                for a, v, b in ((xa, x, xb), (ya, y, yb))]

    slopes = [slope(i) for i in range(n)]
    for i in range(n if closed else n - 1):
        start, end, j = points[i][:2], points[(i + 1) % n][:2], (i + 1) % n
        leave = slopes[i] and [v + m * after / 3 for v, (m, _, after) in zip(start, slopes[i])]
        arrive = slopes[j] and [v - m * before / 3 for v, (m, before, _) in zip(end, slopes[j])]
        if leave is None and arrive is None:
            yield start, end
            continue
        # Next to a corner the piece becomes a plain arc towards its rounded end.
        leave = leave or [a + (e + 1.5 * (c - e) - a) * 2 / 3 for a, e, c in zip(start, end, arrive)]
        arrive = arrive or [e + (a + 1.5 * (c - a) - e) * 2 / 3 for a, e, c in zip(start, end, leave)]
        yield start, leave, arrive, end


def short(value, digits=1):
    text = f'{value:.{digits}f}'
    text = text.rstrip('0').rstrip('.') if '.' in text else text
    return '0' if text in ('-0', '') else text.replace('0.', '.', 1) if text.startswith(('0.', '-0.')) else text


def joined(values, digits=1):
    return ' '.join(short(v, digits) for v in values).replace(' -', '-')


def curve(text, closed=True, digits=1, **where):
    points = place(text, **where) if where else read(text)
    here, out, last = [round(v, digits) for v in points[0][:2]], '', ''
    out = f'M{joined(here, digits)}'
    for piece in bends(points, closed):
        steps = [round(v - h, digits) for point in piece[1:] for v, h in zip(point, here)]
        here = [round(h + s, digits) for h, s in zip(here, steps[-2:])]
        command = 'l' if len(steps) == 2 else 'c'
        text = joined(steps, digits)
        out += text if command == last and text[0] == '-' else f' {text}' if command == last else command + text
        last = command
    return out + ('z' if closed else '')


def lines(points, closed=True, digits=1):
    """Straight edges only."""
    return curve([(x, y, True) for x, y, *_ in points], closed, digits)


def rect(x, y, wide, high, digits=1):
    a, b, c, d = (short(v, digits) for v in (x, y, wide, high))
    return f'M{a} {b}h{c}v{d}h{short(-wide, digits)}z'


def oval(x, y, wide, high=None, digits=1):
    high = wide if high is None else high
    a, b, c = short(wide, digits), short(high, digits), short(2 * wide, digits)
    return f'M{joined((x - wide, y), digits)}a{a} {b} 0 1 0 {c} 0a{a} {b} 0 1 0-{c} 0z'


def tag(name, *inside, **attributes):
    text = ''.join(f' {key.rstrip("_").replace("_", "-")}="{short(value, 3) if isinstance(value, float) else value}"'
                   for key, value in attributes.items() if value is not None)
    return f'<{name}{text}>{"".join(inside)}</{name}>' if inside else f'<{name}{text}/>'


def fill(d, colour, **more):
    return tag('path', d=d, fill=colour, **more)


def ink(d, colour, width, **more):
    return tag('path', d=d, fill='none', stroke=colour, stroke_width=width, stroke_linecap='round',
               stroke_linejoin='round', **more)


def group(*parts, **more):
    return tag('g', *parts, **more)


def about(point, motion, *parts, **more):
    """Lets a movement turn or scale around a point."""
    x, y = point
    return group(group(motion, group(*parts, transform=f'translate({short(-x, 2)} {short(-y, 2)})')), transform=f'translate({short(x, 2)} {short(y, 2)})', **more)


def rays(centre, count, inner, outer, wide, uneven=0., seed=1):
    """Long wedges around a point: speed lines when they point inwards, a rising sun when they start at the middle."""
    pick, (x, y), out = random.Random(seed), centre, ''
    for i in range(count):
        turn = 2 * math.pi * (i + uneven * pick.uniform(-.5, .5)) / count
        tip, half = inner * (1 + uneven * pick.uniform(-.25, .6)), wide * (1 + uneven * pick.uniform(-.7, .7)) / 2
        c, s = math.cos(turn), math.sin(turn)
        out += f'M{x + tip * c:.0f} {y + tip * s:.0f}L{x + outer * c - half * s:.0f} {y + outer * s + half * c:.0f}L{x + outer * c + half * s:.0f} {y + outer * s - half * c:.0f}z'
    return out
