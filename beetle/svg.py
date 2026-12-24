import numpy as np

from .geometry import HEIGHT, WIDTH
from .motion import LOOP, POSES, SAMPLE, TICKS

STEP = SAMPLE[1]
STILL_AT = 2.4

THEMES = {
    'dark': dict(tiles=('#0f5529', '#1d7d37', '#2ea043', '#43c05a', '#6be37b'), board='#151b23', side='#21262d',
                 line='#30363d', name='#f0f6fc', crease='#04110d', feeler='#d98a4a', shadow='#010409'),
    'light': dict(tiles=('#b4f0c1', '#6fd58a', '#4ac26b', '#2da44e', '#116329'), board='#f6f8fa', side='#dfe5ea',
                  line='#d1d9e0', name='#1f2328', crease='#0b2a22', feeler='#8a4a1c', shadow='#0b2a16'),
}


def write_svg(stage, file, theme, label):
    file.write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {HEIGHT}" role="img" aria-label="{label}">'
        f'<style>{style(THEMES[theme])}</style>\n'
        f'<g class="moving">{moving(stage)}</g>\n<g class="still">{still(stage)}</g>\n</svg>\n')


def style(c):
    return ''.join([
        'path{stroke-linejoin:round}',
        f'.facet,.wall{{stroke:{c["crease"]};stroke-opacity:.32;stroke-width:2.4}}',
        f'.board{{fill:{c["board"]};stroke:{c["line"]};stroke-width:3}}.gap{{stroke:none}}',
        f'.side{{fill:{c["side"]};stroke:{c["line"]};stroke-width:3}}',
        *(f'.tile{level}{{fill:{colour}}}' for level, colour in enumerate(c['tiles'])),
        f'.shadow{{fill:{c["shadow"]};stroke:{c["shadow"]};stroke-width:60;opacity:.26}}.soft{{opacity:.2}}',
        '.inner{fill:#1a1533;stroke:#3b2a6b;stroke-width:4}',
        f'.feeler{{fill:none;stroke:{c["feeler"]};stroke-width:11;stroke-linecap:round}}',
        f'.name{{fill:{c["name"]};stroke:{c["name"]};stroke-width:3}}',
        '.still{display:none}',
        '@media(prefers-reduced-motion:reduce){.moving{display:none}.still{display:inline}}',
    ])


def moving(stage):
    out = [f'<g><animate id="loop" attributeName="opacity" values="1;1" begin="0s;loop.end" dur="{LOOP:g}s"/></g>']
    for shape in stage.shapes:
        # A face has no outline outside its visible spans, so browsers skip it.
        parts = ''
        for start, end in shape.visible:
            closed = shape.look != 'feeler'
            parts += animate('d', shape.points, start, end, shape.tolerance, lambda p: path(p, shape.sizes, closed))
            if shape.colour is not None:
                parts += animate('fill', shape.colour * 255, start, end, 10, hexcode)
        if parts:
            out.append(f'<path class="{shape.look}">{parts}</path>')
    return '\n'.join(out)


def still(stage):
    pose = round(STILL_AT / LOOP * (POSES - 1))
    out = []
    for shape in stage.shapes:
        if any(start <= SAMPLE[pose] <= end for start, end in shape.visible):
            fill = '' if shape.colour is None else f' fill="{hexcode(shape.colour[pose] * 255)}"'
            outline = path(shape.points[pose], shape.sizes, shape.look != 'feeler')
            out.append(f'<path class="{shape.look}"{fill} d="{outline}"/>')
    return '\n'.join(out)


def animate(attribute, values, start, end, tolerance, write):
    ticks = np.unique(np.concatenate([[start], SAMPLE[(SAMPLE > start) & (SAMPLE < end)], [end]]))
    place = ticks / STEP
    low = np.minimum(place.astype(int), POSES - 2)
    part = (place - low).reshape(-1, *[1] * (values.ndim - 1))
    poses = values[low] * (1 - part) + values[low + 1] * part
    keep = keyframes(poses, tolerance)
    texts = [write(poses[k]) for k in keep]

    begin = 'loop.begin' + (f'+{number(start / TICKS * LOOP, 3)}s' if start else '')
    timing = f'begin="{begin}" dur="{number((end - start) / TICKS * LOOP, 3)}s"'
    if len(set(texts)) == 1:
        return f'<set attributeName="{attribute}" to="{texts[0]}" {timing}/>'
    times = ';'.join('1' if k == keep[-1] else number((ticks[k] - start) / (end - start), 4) for k in keep)
    return f'<animate attributeName="{attribute}" values="{";".join(texts)}" keyTimes="{times}" {timing}/>'


def keyframes(values, tolerance):
    """Ramer-Douglas-Peucker: drop every pose that a straight line already gives."""
    x = values.reshape(len(values), -1).astype(float)
    keep, todo = {0, len(x) - 1}, [(0, len(x) - 1)]
    while todo:
        a, b = todo.pop()
        if b - a > 1:
            u = ((np.arange(a + 1, b) - a) / (b - a))[:, None]
            miss = np.abs(x[a + 1:b] - (x[a] * (1 - u) + x[b] * u)).max(1)
            worst = int(miss.argmax())
            if miss[worst] > tolerance:
                keep.add(a + 1 + worst)
                todo += [(a, a + 1 + worst), (a + 1 + worst, b)]
    return sorted(keep)


def path(points, sizes, closed):
    text, points = '', np.rint(points).astype(int)
    for loop in np.split(points, np.cumsum(sizes)[:-1]):
        steps = ' '.join(map(str, (loop[1:] - loop[:-1]).ravel())).replace(' -', '-')
        text += f'M{loop[0][0]} {loop[0][1]}l{steps}' + ('z' if closed else '')
    return text


def hexcode(colour):
    return '#%02x%02x%02x' % tuple(np.rint(np.clip(colour, 0, 255)).astype(int))


def number(value, digits):
    return f'{value:.{digits}f}'.rstrip('0').rstrip('.').removeprefix('0') or '0'
