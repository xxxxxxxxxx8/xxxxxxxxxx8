"""The room at night, drawn by hand from the wall to the things on the desk."""
import random

from .clock import steps, swinging
from .insects import jewel, moth, stag
from .palette import *
from .pen import HEIGHT, WIDTH, curve, fill, group, ink, lines, oval, rect, tag

EYE_X, EYE_Y, LENS = 1000, 394, 1457
SCREEN = 700, 232, 600, 324
WALL_AT, DESK_FROM, DESK_TO, DESK_UP = 330, 330, 225, -58


def spot(x, y, z):
    """A place in the room, in centimetres from the eye, as a point in the picture."""
    zoom = LENS / z
    return EYE_X + x * zoom, EYE_Y - y * zoom


def plane(*corners):
    return lines([spot(*corner) for corner in corners])


def box(x0, x1, y0, y1, z0, z1, front, side, lid):
    parts = []
    if y1 < 0 or y0 > 0:
        y = y1 if y1 < 0 else y0
        parts.append(fill(plane((x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)), lid))
    if x0 > 0 or x1 < 0:
        x = x0 if x0 > 0 else x1
        parts.append(fill(plane((x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)), side))
    return ''.join(parts) + fill(plane((x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)), front)


def wall():
    return group(
        fill(rect(0, 0, WIDTH, HEIGHT), WALL),
        fill(oval(1000, 396, 470, 330), '#282766'), fill(oval(1000, 396, 404, 262), '#263a78'),
        fill(oval(1000, 112, 236, 200), '#3c2062'), fill(oval(1000, 112, 168, 146), '#592164'), fill(oval(1000, 112, 118), '#7b2468'),
        fill(rect(0, 566, WIDTH, 300), WALL_LOW), fill(rect(0, 556, WIDTH, 10), WALL_LIT),
        fill(curve('640,566! 700,640 1300,640 1360,566!'), '#1f2c5e'), fill(rect(640, 556, 720, 10), '#2f5f94'), id='wall')


def radiator():
    fins = [fill(rect(146 + i * 25, 548, 19, 96), '#3a3180') + fill(rect(146 + i * 25, 548, 5, 96), '#5a4da8') for i in range(13)]
    return group(fill(rect(140, 556, 330, 7) + rect(140, 624, 330, 7), '#2a2260'), *fins, id='radiator')


TOWERS = (322, 4, 10), (365, 5, 15), (417, 3, 19), (452, 6, 11), (513, 4, 17), (556, 5, 13)
CELL_X, CELL_Y, STREET = 8.6, 11.4, 440


def city(days):
    """One window for each day of the past year, row by row and tower by tower. A brighter window is a day with more contributions."""
    far = '174,392! 196,392! 196,368! 226,368! 226,352! 240,352! 240,372! 262,372! 262,340! 296,340! 296,364! 330,364! ' \
          '330,318! 352,318! 352,334! 392,334! 392,300! 430,300! 430,326! 470,326! 470,290! 480,290! 480,270! 500,270! ' \
          '500,290! 512,290! 512,330! 560,330! 560,306! 604,306! 604,342! 634,342! 634,478! 174,478!'
    near = '174,428! 214,428! 214,410! 246,410! 246,436! 300,436! 300,420! 322,420! 322,478! 174,478!'
    blocks, glass = '', ['' for _ in LIT]
    days = list(days)
    for x, columns, rows in TOWERS:
        wide, top = columns * CELL_X + 6, STREET - rows * CELL_Y - 8
        blocks += rect(x, top, wide, 478 - top)
        for row in range(rows):
            for column in range(columns):
                level = days.pop(0) if days else 0
                glass[level] += rect(x + 4.2 + column * CELL_X, top + 7 + row * CELL_Y, 6, 7.2)
    roofs = rect(376, 253, 14, 9) + rect(434, 201, 3, 16) + rect(466, 299, 22, 8) + rect(530, 222, 9, 16) + rect(571, 275, 18, 9)
    street = '318,478! 318,446! 340,446! 340,440! 372,440! 372,452! 410,452! 410,444! 452,444! 452,456! 498,456! 498,442! ' \
             '520,442! 520,450! 566,450! 566,438! 606,438! 606,478!'
    return group(
        fill(curve(far), '#4a2f8c'), fill(curve(near), '#211a52'),
        fill(blocks + roofs, COAL), *(fill(d, colour) for d, colour in zip(glass, LIT) if d),
        fill(curve(street), INK),
        fill(oval(435.5, 200, 2.6) + oval(490, 268, 2.2), CRIMSON),
        id='city')


def rain(live, seed=3):
    """Two sheets of rain. Each one is drawn twice, so that it can fall for ever without a seam."""
    pick, sheets, fall = random.Random(seed), '', 420
    for drops, long, colour, wide, last in ((40, (12, 26), '#8f9bea', 1.3, 1), (24, (28, 52), '#cfd7ff', 1.8, .64)):
        streaks = ''
        for _ in range(drops):
            x, y, size = pick.uniform(176, 720), pick.uniform(60, 60 + fall), pick.uniform(*long)
            for up in (0, fall) if live else (0,):
                streaks += f'M{x + up * .22:.0f} {y - up:.0f}l{-size * .22:.1f} {size:.0f}'
        move = tag('animateTransform', attributeName='transform', type='translate', values=f'0 0;{-fall * .22:.1f} {fall}', dur=f'{last}s', repeatCount='indefinite')
        sheets += tag('path', *([move] if live else []), d=streaks, fill='none', stroke=colour, stroke_width=wide, opacity=.5)
    return group(sheets, id='rain')


def sky(days):
    x, y, wide, high = 174, 87, 460, 391
    bands = '174,196! 236,182 330,204 420,178 520,196 634,176!', '174,268! 250,254 340,276 450,248 540,268 634,246!', \
            '174,338! 260,326 350,344 470,322 560,338 634,322!', '174,398! 280,388 400,402 520,386 634,396!'
    air = [fill(rect(x, y, wide, high), SKY[0])]
    air += [fill(curve(f'{band} 634,478! 174,478!'), colour) for band, colour in zip(bands, SKY[1:])]
    moon = group(fill(oval(272, 238, 146), MOON, opacity=.08), fill(oval(272, 238, 114), MOON, opacity=.13),
                 fill(oval(272, 238, 88), MOON),
                 fill(curve('226,196 250,180 276,190 270,212 244,222 224,216') + curve('296,232 318,226 334,244 322,264 300,258')
                      + curve('232,252 250,246 262,262 250,280 232,274') + oval(300, 190, 9, 7) + oval(282, 292, 13, 8), MOON_SPOT),
                 id='moon')
    clouds = fill(curve('174,268! 206,254 246,262 290,250 336,262 366,258 392,270 340,280 286,276 230,286 174,284!')
                  + curve('300,170 336,162 380,168 420,160 452,168 410,176 350,178'), SKY[2])
    return group(*air, moon, clouds, city(days), id='sky')


def pane():
    jamb = fill(lines([(139, 74), (174, 87), (174, 478), (139, 482)]), WOOD_LIT)
    lintel = fill(lines([(139, 74), (634, 74), (634, 87), (174, 87)]), COAL)
    sash = fill(rect(174, 87, 460, 9) + rect(174, 87, 9, 391) + rect(432, 87, 13, 391) + rect(174, 469, 460, 9), INK) \
        + fill(rect(445, 96, 2, 373) + rect(183, 96, 2, 373), '#5b4fae')
    trim = fill(rect(123, 58, 527, 16) + rect(123, 74, 16, 408) + rect(634, 74, 16, 408), WOOD_LIT) + fill(rect(123, 58, 527, 3), EDGE)
    sill = fill(lines([(174, 478), (634, 478), (651, 482), (621, 490), (46, 490), (121, 482)]), '#5a4da8') \
        + fill(rect(46, 490, 575, 16), WOOD_LIT) + fill(rect(46, 490, 575, 2.5), '#a9a3f0')
    glare = fill(lines([(196, 300), (300, 96), (336, 96), (210, 344)]) + lines([(470, 420), (600, 160), (610, 160), (484, 420)]), '#ffffff', opacity=.05)
    return group(glare, sash, jamb, lintel, trim, sill, id='pane')


def window(days, live):
    return group(sky(days), group(rain(live), clip_path='url(#opening)'), pane(), id='window')


def neon(live):
    tubes = curve('-25,-36! 25,-36! 25,-4! -25,-4! -25,-36!', at=(1000, 116), closed=False) \
        + curve('0,-54 0,32', False, at=(1000, 116)) + curve('-36,37 0,32 32,27', False, at=(1000, 116)) \
        + curve('20,10 30,24 38,41', False, at=(1000, 116))
    ring = oval(1000, 116, 78)
    mounts = rect(996, 0, 3, 38) + rect(930, 0, 3, 82) + rect(1066, 0, 3, 82)
    off = group(fill(mounts, INK), fill(oval(1000, 116, 88), '#3b1245'), ink(tubes, '#8c1d4a', 9), ink(ring, '#8c1d4a', 7), id='tubes')
    light = ink(tubes + ring, CRIMSON, 17, opacity=.28) + ink(tubes, CRIMSON, 9) + ink(ring, CRIMSON, 7) + ink(tubes + ring, CRIMSON_CORE, 2.8)
    flicker = [steps('opacity', {0: 1, 1.62: .2, 1.68: 1, 1.8: .1, 1.9: .75, 1.96: 1, 15.4: .4, 15.46: 1})] if live else []
    return group(off, group(*flicker, light), id='neon')


def framed(x, y, wide, high, insect, name):
    """A specimen box on the wall. Its label is too small to read, so the name is only a line of that length."""
    return ''.join([
        fill(rect(x + 5, y + 8, wide, high), '#150f36'), fill(rect(x, y, wide, high), WOOD_LIT), fill(rect(x, y, wide, 3), EDGE),
        fill(rect(x + 9, y + 9, wide - 18, high - 18), '#c4b2bd'), fill(rect(x + 9, y + 9, wide - 18, 6), '#8f7d9d'),
        insect, fill(rect(x + wide / 2 - 17, y + high - 24, 34, 9), CREAM),
        ink(f'M{x + wide / 2 - 12:.0f} {y + high - 19.5:.0f}h{name}', '#6a5575', 1.6)])


def frames():
    return group(
        framed(738, 58, 150, 112, moth((813, 104), .92, '#8e2f5d', '#d9763c', '#3a1d44', '#f7d08a'), 20),
        framed(1120, 50, 94, 122, stag((1167, 112), .62, '#43224f', '#2c1740', '#2c1740', '#8b4a7a'), 18),
        framed(1232, 50, 94, 122, jewel((1279, 100), .72, '#0c6d74', '#3fd4a8', '#2c1740'), 19), id='frames')


def jar(x, base, wide, high, bugs, live):
    """A jar on a shelf, lit from inside by the beetles in it."""
    top, mid = base - high, x + wide / 2
    body = curve(f'{x},{base - 8} {x},{top + 28} {x + 9},{top + 13}! {x + wide - 9},{top + 13}! {x + wide},{top + 28} '
                 f'{x + wide},{base - 8} {x + wide - 8},{base}! {x + 8},{base}!')
    glow = f'{x + 3},{base - 6} {x + 3},{base - high * .62} {mid},{base - high * .74} {x + wide - 3},{base - high * .62} {x + wide - 3},{base - 6} {mid},{base - 1}'
    out = [fill(body, '#33285f'), fill(curve(glow), '#6b3a5c'), fill(curve(glow, at=(mid * .28, base * .28), size=.72), '#a85a4a')]
    for i, (dx, dy, turn) in enumerate(bugs):
        crawl = [swinging('translate', ('0 0', f'{5 - 3 * i} {i - 4}', f'{i - 2} -7', '-4 -2', '0 0'), 3.2 if i % 2 else 4)] if live else []
        out.append(group(*crawl, fill(oval(mid + dx, base + dy, 13), AMBER, opacity=.30), fill(oval(mid + dx, base + dy, 8.5), AMBER, opacity=.55),
                         stag((mid + dx, base + dy), .15, '#fff6cf', '#fff6cf', '#4a2433', turn=turn)))
    shine = f'{x + wide - 12},{top + 22}! {x + wide - 3},{top + 34} {x + wide - 3},{base - 14} {x + wide - 10},{base - 8}! {x + wide - 8},{base - high * .5}'
    return ''.join(out) + fill(curve(shine), '#ffffff', opacity=.14) \
        + ink(body, '#b5b0ff', 1.8, opacity=.75) + ink(f'M{x + 8} {top + 34}v{high * .4:.0f}', '#ffffff', 3, opacity=.6) \
        + fill(rect(x + 5, top, wide - 10, 14), '#a8714e') + fill(rect(x + 5, top, wide - 10, 4), '#e6b083')


def books(x, base, spines):
    out = ''
    for wide, high, colour, band in spines:
        out += fill(rect(x, base - high, wide, high), colour) + fill(rect(x, base - high, 2, high), '#ffffff', opacity=.16)
        if band:
            out += fill(rect(x, base - high + 12, wide, 5) + rect(x, base - 18, wide, 3), band)
        x += wide + 1.5
    return out


def shelf():
    deep, front, left = 330, 306, 80
    k = LENS / front
    x0, ups = EYE_X + left * k, (76, 38, 3, -34)
    boards = [round(EYE_Y - up * k) for up in ups]
    back = fill(plane((left, 78, deep), (140, 78, deep), (140, -36, deep), (left, -36, deep)), '#1a1444')
    side = fill(plane((left, 79, front), (left, -37, front), (left, -37, deep), (left, 79, deep)), '#5b2560')
    parts = []
    for up in ups:
        parts.append(box(left, 140, up - 2.4, up, front, deep, WOOD_LIT, WOOD, '#120e32' if up > 0 else '#3b2f78'))
        parts.append(fill(rect(x0, EYE_Y - up * k, 300, 2.5), EDGE))
    first, third = boards[1], boards[3]
    things = [
        books(x0 + 12, first, [(17, 104, '#7a2450', CREAM_SHADE), (21, 92, '#28457d', None), (14, 110, '#463487', AMBER_DEEP), (24, 98, '#1d6a75', CREAM_SHADE)]),
        fill(lines([(x0 + 97, first), (x0 + 112, first), (x0 + 148, first - 92), (x0 + 134, first - 98)]), '#8d3048'),
        fill(rect(x0 + 158, first - 62, 80, 62), '#4b3a86') + fill(rect(x0 + 158, first - 62, 80, 9), '#6a57b4') + fill(rect(x0 + 180, first - 40, 34, 17), CREAM),
        books(x0 + 14, third, [(26, 118, '#30285f', CREAM_SHADE), (18, 132, '#7c2748', AMBER), (23, 112, '#225a77', None), (17, 126, '#52398a', CREAM_SHADE), (28, 104, '#2a2158', AMBER_DEEP)]),
        fill(rect(x0 + 138, third - 46, 92, 46), '#5a2b5c') + fill(rect(x0 + 138, third - 46, 92, 7), '#8a4680') + fill(rect(x0 + 160, third - 32, 40, 18), CREAM),
        fill(rect(x0 + 146, third - 92, 76, 46), '#3c2f78') + fill(rect(x0 + 146, third - 92, 76, 7), '#6152ad') + fill(rect(x0 + 164, third - 78, 40, 18), CREAM)]
    return group(back, side, *parts, *things, id='shelf')


def jars(live):
    left, base = 1386, 380
    return group(jar(left + 4, base, 62, 112, [(-12, -24, -30), (13, -46, 40), (4, -76, 10)], live),
                 jar(left + 76, base, 50, 84, [(-6, -20, 60), (8, -44, -20)], live),
                 jar(left + 136, base, 74, 126, [(-18, -26, 20), (14, -52, -50), (-6, -84, 5), (20, -18, 80)], live), id='jars')


def desk():
    up, k = DESK_UP, LENS / DESK_TO
    front = EYE_Y - up * k
    drawer = fill(rect(1130, front + 34, 470, 70), '#17113c') + fill(rect(1130, front + 34, 470, 3), '#3f3275') \
        + fill(rect(1320, front + 52, 92, 7), '#6a5aa8')
    return group(
        fill(plane((-240, up, DESK_FROM), (150, up, DESK_FROM), (150, up, DESK_TO), (-240, up, DESK_TO)), WOOD),
        fill(plane((-66, up, 312), (66, up, 312), (92, up, DESK_TO), (-92, up, DESK_TO)), '#234372'),
        fill(plane((-38, up, 268), (40, up, 268), (52, up, DESK_TO), (-52, up, DESK_TO)), '#2a6f8c'),
        fill(plane((-215, up, 318), (-160, up, 318), (-128, up, DESK_TO), (-196, up, DESK_TO)), '#4b3f91'),
        fill(rect(0, front, WIDTH, 25), WOOD_LIT), fill(rect(0, front, WIDTH, 3), EDGE), fill(rect(700, front, 640, 3), TEAL),
        fill(rect(0, front + 25, WIDTH, 80), INK), drawer, id='desk')


def cabinet():
    """The specimen drawers that the monitor stands on."""
    z, x0, x1 = 262, -46, 46
    k = LENS / z
    out = [box(x0, x1, DESK_UP, -43, z, 292, '#3a2a68', WOOD, '#2c5f86')]
    left, top, wide, high = EYE_X + x0 * k, EYE_Y + 43 * k, (x1 - x0) * k, 15 * k
    cell = (wide - 12) / 6
    for row in range(2):
        for column in range(6):
            x, y = left + 6 + column * cell, top + 7 + row * (high - 10) / 2
            out += [fill(rect(x + 2, y, cell - 4, (high - 18) / 2), '#51397f'), fill(rect(x + 2, y, cell - 4, 2.5), '#8d6fc0'),
                    fill(rect(x + 14, y + 10, cell - 40, 14), CREAM), fill(oval(x + cell - 15, y + 17, 4), AMBER)]
    return group(*out, id='cabinet')


def bezel():
    x, y, wide, high = SCREEN
    a, b, c, d = x - 12, y - 12, x + wide + 12, y + high + 24
    frame = f'M{a + 8} {b}H{c - 8}Q{c} {b} {c} {b + 8}V{d - 8}Q{c} {d} {c - 8} {d}H{a + 8}Q{a} {d} {a} {d - 8}V{b + 8}Q{a} {b} {a + 8} {b}Z'
    return group(
        fill(lines([(968, 578), (1032, 578), (1042, 622), (958, 622)]), COAL), fill(lines([(900, 622), (1100, 622), (1112, 634), (888, 634)]), INK),
        fill(rect(888, 634, 224, 3), '#3aa3b0'), fill(frame, INK), fill(rect(a + 8, b, wide + 8, 2.5), '#d13d78'), fill(rect(c - 2.5, b + 8, 2.5, high + 20), '#3aa3b0'),
        fill(rect(x, y + high, wide, 2), TEAL), fill(oval(1000, 569, 3), CRIMSON), id='bezel')


def monitor(world):
    """The world is drawn as large as the picture and shrunk to the size of the glass."""
    x, y, wide, _ = SCREEN
    return group(bezel(), group(group(world, transform=f'translate({x} {y}) scale({wide / WIDTH:g})'), id='screen', clip_path='url(#glass)'), id='monitor')


def mug(live):
    x, base = 1297, 741
    clouds = ''
    for dx, dy, wide, clear, last in ((-8, -68, 5, .5, 2), (9, -70, 4, .38, 1.6)):
        one, two = (f'M{x + dx} {base + dy}c{side * -10} -16 {side * 10} -26 0 -44s{side * 8} -26 {side * 2} -40' for side in (1, -1))
        wave = [tag('animate', attributeName='d', values=f'{one};{two};{one}', dur=f'{last}s', repeatCount='indefinite')] if live else []
        clouds += tag('path', *wave, d=one, fill='none', stroke='#e8e4ff', stroke_width=wide, stroke_linecap='round', opacity=clear)
    cup = group(
        fill(oval(x + 4, base, 38, 7), '#150f36'),
        ink(f'M{x + 24} {base - 48}c22-6 26 30-2 32', '#7a1f4b', 8),
        fill(curve(f'{x - 27},{base - 60}! {x + 27},{base - 60}! {x + 25},{base - 6} {x + 16},{base + 3} {x - 16},{base + 3} {x - 25},{base - 6}'), '#a92650'),
        fill(curve(f'{x - 27},{base - 60}! {x - 12},{base - 60}! {x - 12},{base + 3}! {x - 18},{base + 2} {x - 25},{base - 6}'), '#ff6d86'),
        fill(oval(x, base - 60, 27, 7), '#d64a6d'), fill(oval(x, base - 59, 22, 5), '#3a1530'), id='cup')
    return group(cup, group(clouds, id='steam'), id='mug')


def lamp():
    """A magnifier lamp over the spreading board, where the next beetle is being pinned."""
    board = box(66, 104, DESK_UP, DESK_UP + 4, 238, 256, '#b99a83', '#8d6b74', '#e8d2a8')
    where = spot(85, DESK_UP + 4, 247)
    return group(
        fill(lines([(1452, 560), (1530, 560), (1600, 700), (1600, 770), (1330, 770)]), '#ffd98a', opacity=.10),
        fill(plane((60, DESK_UP, 262), (112, DESK_UP, 262), (118, DESK_UP, 230), (52, DESK_UP, 230)), '#7b5a6b'),
        board, stag(where, (.36, .2), '#1c7f86', '#173f5e', '#2c1740', '#8ff0d8'),
        fill(rect(where[0] - 58, where[1] + 2, 26, 12), CREAM),
        ink('M1580 742L1588 612L1500 524', '#171136', 11), ink('M1577 742L1585 612L1498 524', '#6d5fc0', 3),
        fill(oval(1580, 744, 46, 11), '#171136'),
        fill(curve('1440,548! 1452,524 1492,508 1530,526 1540,552!'), '#2a2158'), fill(curve('1440,548! 1450,526 1488,510 1470,528 1460,548!'), '#8a7ee0'),
        fill(oval(1490, 551, 51, 9), AMBER_LIGHT), fill(oval(1490, 551, 40, 5.5), '#fffbe6'), id='lamp')


def keyboard():
    up = DESK_UP + 1.6
    keys = ''
    for row in range(4):
        z0, z1 = 231 + row * 4.4, 234.4 + row * 4.4
        for column in range(15):
            x0 = -10 + column * 2.9
            keys += plane((x0, up, z0), (x0 + 2.4, up, z0), (x0 + 2.4, up, z1), (x0, up, z1))
    return group(box(-12, 35, DESK_UP, up, 229.5, 250, INK, INK, COAL), fill(keys, '#3d8ea6'), id='keyboard')


def net():
    hoop = curve('12,196 58,150 124,160 146,206 104,250 40,246')
    bag = curve('12,196! 40,246 104,250 146,206! 152,262 140,330 122,392 92,440 78,456! 56,418 32,350 14,266')
    mesh = ''.join(curve(line, False) for line in (
        '34,240 52,330 78,450', '66,252 78,340 80,450', '98,252 106,340 80,450', '128,236 132,320 82,450',
        '14,262 60,286 114,284 151,258', '24,322 66,340 110,338 142,318', '44,382 72,394 100,392 126,378'))
    return group(
        fill(bag, '#7f78cf', opacity=.36), fill(curve('104,250! 146,206! 152,262 140,330 122,392 92,440 78,456! 108,380 116,310'), '#d5d1ff', opacity=.24),
        ink(mesh, '#d5d1ff', 1.4, opacity=.45),
        ink('M22 880L70 262', '#171136', 15), ink('M18 880L66 262', '#a8747a', 4.5), ink('M24 880L72 262', '#5a3a5e', 5), ink('M64 290L73 236', '#d5c8ff', 9),
        ink(hoop, '#171136', 9), ink(hoop, '#c4bcfa', 3.4), id='net')


def clutter():
    """Books, last night's noodles and the cables on the left of the desk."""
    stack = [box(-190, -150, DESK_UP, DESK_UP + 5, 262, 290, '#7a2450', '#4b1840', '#a63d66'),
             box(-187, -153, DESK_UP + 5, DESK_UP + 9, 263, 288, '#2a4f86', '#1b3160', '#4a78b0'),
             box(-191, -156, DESK_UP + 9, DESK_UP + 14.5, 264, 291, '#4a3690', '#2f2264', '#7463c4')]
    cup = ''.join([fill(curve('246,684! 306,684! 296,748 290,753 262,753 256,748'), '#e8dcc6'), fill(curve('246,684! 262,684! 268,753! 262,753 256,748'), '#ffffff'),
                   fill(curve('250,704! 303,704! 299,728! 254,728!'), CRIMSON), fill(oval(276, 684, 30, 6.5), '#b7a6b4'), fill(oval(276, 684, 25, 4.8), '#8a5a35'),
                   ink('M262 684L318 632M270 685L330 640', '#c98a5a', 3.6)])
    return group(*stack, cup, id='clutter')


def openings():
    """The glass of the window and of the monitor, for everything that must stay behind them."""
    return tag('clipPath', tag('path', d=rect(174, 87, 460, 391)), id='opening') + tag('clipPath', tag('path', d=rect(*SCREEN)), id='glass')


def behind_glass(days, live, pet):
    """Everything further away than the monitor's picture, back to front."""
    return [wall(), window(days, live), radiator(), pet, neon(live), frames(), shelf(), jars(live), desk(), cabinet()]


def before_glass(live):
    return [keyboard(), mug(live), lamp(), clutter(), net()]
