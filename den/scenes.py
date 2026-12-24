"""What the monitor shows: the hunt, the chase and the title. All of it is drawn as large as the whole picture."""
import random

import numpy as np

from . import title as words
from .clock import *
from .letters import face
from .moves import cycle, halved, once, solid_outline, still
from .palette import *
from .pen import HEIGHT, WIDTH, about, fill, group, ink, oval, rays, rect, short, tag
from .world import AHEAD, BEHIND, HAZE, NIGHT, STRIDE, TILES, WEEK, Lens, Shot, draw_body, draw_legs, draw_shadow, haze, mix, road, tiles

EYE, TARGET, CENTRE = (-6.2, -3.4, 4.4), (1.6, 0, .2), (960, 352)


def brief(colour):
    """Six digits of colour in three, which nobody can tell apart in a tile."""
    return '#' + ''.join('%x' % min(15, round(int(colour[i:i + 2], 16) / 17)) for i in (1, 3, 5))


def pavement(weeks, live):
    """Every tile moves on by one place in the time of a week and then takes the colour of the next one."""
    moments = np.linspace(0, WEEK, 7)
    shot = Shot(Lens(len(moments), EYE, TARGET, centre=CENTRE))
    out = ''
    for slot in range(AHEAD, -BEHIND - 1, -1):
        for day in range(7):
            shot.shapes = []
            shot.flat(tiles(slot - moments / WEEK, [(day, day)]), '')
            for shape in shot.shapes:
                colours = [brief(mix(TILES[weeks[(slot + i) % len(weeks)][day]], HAZE, haze(slot))) for i in range(len(weeks))]
                shape['colour'] = colours[0]
                painted = cycle(shape, moments)
                if live:
                    change = tag('animate', attributeName='fill', values=';'.join(colours), calcMode='discrete', dur=seconds(WEEK * len(weeks)), **FOREVER)
                    out += painted.replace('</path>', change + '</path>')
                else:
                    out += still(shot)
    return out


def runner(live):
    moments = np.linspace(0, STRIDE, 17)
    lens = Lens(len(moments), EYE, TARGET, centre=CENTRE)
    ground, limbs, body = Shot(lens), Shot(lens), Shot(lens)
    draw_shadow(ground)
    draw_legs(limbs, moments / STRIDE)
    draw_body(body)
    if not live:
        return still(ground) + still(limbs) + still(body)
    sway = swinging('translate', ('0 0', '0 -7', '0 0'), STRIDE / 2), swinging('rotate', ('-.7 1800 760', '.7 1800 760', '-.7 1800 760'), STRIDE)
    return still(ground) + ''.join(cycle(shape, moments, .6) for shape in limbs.shapes) + group(sway[0], group(sway[1], still(body)))


LETTER, LINE_X, LINE_Y = 100, 540, 826


def terminal(live):
    """The command line at the lower edge of the monitor, typed letter by letter."""
    font, command = face('screen'), 'hunt --quietly'
    wide = font.width('m', LETTER)
    start = LINE_X + 2 * wide
    bar = fill(rect(0, 714, WIDTH, 150), INKY) + fill(font.outline('$', LINE_X, LINE_Y, LETTER), TEAL)
    typed = fill(font.outline(command, start, LINE_Y, LETTER), '#b9fff0')
    cursor = fill(rect(start, LINE_Y - 80, wide * .86, 100), TEAL)
    if not live:
        return bar + typed + group(cursor, transform=f'translate({short(len(command) * wide)})')
    pace = (TYPING[1] - TYPING[0]) / len(command)
    at = {TYPING[0] + i * pace: f'{short(i * wide)} 0' for i in range(len(command) + 1)} | {SWITCH: '0 0'}
    return bar + typed + group(steps('transform', at, kind='translate'), fill(rect(start, 730, WIDTH, 134), INKY), group(steps('opacity', {0: 1, .5: 0}, length=1), cursor))


def report():
    """The answer covers the command line, and drops out of the picture once we are inside."""
    return group(visible((FOUND, INSIDE + .4)), group(
        keyed('transform', {INSIDE: '0 0', INSIDE + .35: '0 170'}, 'translate'),
        fill(rect(0, 714, WIDTH, 150), '#8f1540'), fill(face('screen').outline('found one', LINE_X, LINE_Y, LETTER), MOON)), display='none')


def hunt(weeks, live):
    view = Shot(Lens(1, EYE, TARGET, centre=CENTRE))
    backdrop(view)
    return fill(rect(0, 0, WIDTH, HEIGHT), HORIZON) + halved(still(view), pavement(weeks, live), runner(live)) + terminal(live)


FLIGHT = {  # second: the eye, what it looks at, the tilt of the picture and the lens
    INSIDE: (*EYE, *TARGET, 0, 1500, *CENTRE),
    8.25: (-3.3, -4.6, 2.0, .7, 0, .5, -.12, 1300, 800, 440),
    8.95: (.6, -5.0, 1.9, .5, 0, .4, .02, 1250, 800, 440),
    LOCKED: (3.6, -3.6, 2.9, .5, 0, .25, .17, 1400, 800, 440),
    IMPACT: (3.9, -3.3, 2.9, .55, 0, .25, .19, 1540, 800, 440)}
HORIZON, SEA, DAWN, STAR, INKY = '#0c3558', '#081f3a', '#15586f', '#1f98a0', '#061a2b'


def flight():
    """The camera from the glass to the last blow, and how many weeks have passed at each moment."""
    t = np.arange(round((IMPACT - INSIDE) * 40) + 1) / 40 + INSIDE
    at = glide(t, FLIGHT)
    speed = 1 - .9 * between(t, LOCKED - .45, LOCKED + .05)
    passed = INSIDE / WEEK + np.concatenate([[0], np.cumsum((speed[1:] + speed[:-1]) / 2)]) / 40 / WEEK
    return t, Lens(len(t), at[:, :3], at[:, 3:6], at[:, 6], at[:, 7], at[:, 8:10]), passed


def backdrop(shot):
    """The night beyond the road: a horizon, a band of light on it and one large star."""
    lens = shot.lens
    turn = np.arange(72) * np.pi / 36
    ring = np.stack([80 * np.cos(turn), 80 * np.sin(turn), 0 * turn], -1)
    at, _, far = lens.see(np.repeat(ring[None], lens.moments, 0))
    star, grow, near = lens.see(np.repeat(np.array([[[-60, 46, 9.]]]), lens.moments, 0))
    circle = np.arange(40) * np.pi / 20
    shot.add(star + 330 * np.stack([np.cos(circle), np.sin(circle)], -1)[None] * (grow / 20)[..., None], STAR, near[:, 0] > 5)
    for up, colour in ((90, DAWN), (0, SEA)):
        edge = []
        for q, depth in zip(at, far):
            q = q[depth > 8]
            left, right = q[q[:, 0].argmin()], q[q[:, 0].argmax()]
            slope = (right[1] - left[1]) / (right[0] - left[0])
            middle = left[1] - slope * left[0] - up
            edge.append([(-40, middle - 40 * slope), (WIDTH + 40, middle + (WIDTH + 40) * slope), (WIDTH + 40, 1800), (-40, 1800)])
        edge = np.clip(np.array(edge), -900, 1800)
        shot.add(edge, colour, edge[:, :2, 1].min(1) < HEIGHT + 20)


def sparks(shot, passed, side, count=16):
    """Bright dust beside the road, which shows how fast we are."""
    pick = random.Random(side)
    for _ in range(count):
        x, y, z = passed[0] + pick.uniform(-2, passed[-1] - passed[0] + 6), side * pick.uniform(3.9, 6.5), pick.uniform(.2, 2.4)
        streak = np.array([(x, y, z), (x + pick.uniform(.5, 1.1), y, z)])[None] - np.stack([passed, 0 * passed, 0 * passed], -1)[:, None]
        shot.flat(streak, pick.choice(('#7df5dd', '#c4ffb0', '#3fbfc0')), line=pick.choice((3, 4, 5)))


def chase(weeks):
    """The run seen from a flying camera, and the outline of the beetle at the moment of the blow."""
    t, lens, passed = flight()
    scenery, far_legs, body, near_legs, front = (Shot(lens) for _ in range(5))
    backdrop(scenery)
    road(scenery, weeks, passed)
    sparks(scenery, passed, 1)
    draw_shadow(scenery)
    draw_legs(far_legs, passed / 2, (1,))
    draw_body(body)
    draw_legs(near_legs, passed / 2, (-1,))
    sparks(front, passed, -1)
    layers = [''.join(once(shape, t) for shape in shot.shapes) for shot in (scenery, far_legs, body, near_legs, front)]
    layers[2] = group(keyed('transform', {INSIDE + i * WEEK / 2: f'0 {-9 * (i % 2)}' for i in range(13)}, 'translate'), layers[2])
    caught = ''.join(solid_outline(shape, -1) for shot in (far_legs, body, near_legs) for shape in shot.shapes if shape['shown'][-1] and 'line' not in shape)
    return fill(rect(0, 0, WIDTH, HEIGHT), HORIZON) + halved(*layers), caught


AIM = 852, 400


def aim():
    """The target frame closes on the beetle in two jerks."""
    x, y = AIM
    corner = ''.join(f'M{a * 400} {b * 170}V{b * 275}H{a * 290}' for a in (-1, 1) for b in (-1, 1))
    cross = 'M-1700 0H-430M430 0H1700M0-1200V-305M0 305V1200'
    marks = 'M-206 0H-176M206 0H176M0-206V-176M0 206V176'
    start = LOCKED - .6
    size = {start: 2.6, start + .28: 1.3, start + .4: 1.36, LOCKED: 1, LOCKED + .06: .94, LOCKED + .13: 1, IMPACT: .97}
    turn = {start: -30, start + .28: -9, start + .4: -11, LOCKED: 0}
    ring = [ink(oval(0, 0, 190), INKY, 13, opacity=.55), ink(oval(0, 0, 190), MOON, 6, stroke_dasharray='86 33.4')]
    label = group(visible((LOCKED + .1, IMPACT)), fill(rect(48, 296, 352, 74), CRIMSON), fill(face('screen').outline('hold still', 64, 350, 54), '#ffffff'), display='none')
    pulse = group(visible((LOCKED, LOCKED + .32)), tag('circle', keyed('r', {LOCKED: 190, LOCKED + .32: 420}), keyed('opacity', {LOCKED: .9, LOCKED + .32: 0}),
                                                       r=190, fill='none', stroke='#ffffff', stroke_width=10), display='none')
    return group(visible((start, IMPACT)), group(
        pulse, group(keyed('transform', size, 'scale'), ink(cross, MOON, 2.5, opacity=.75), group(
            keyed('transform', turn, 'rotate'), group(keyed('transform', {start: 0, IMPACT: 70}, 'rotate'), *ring), ink(marks, MOON, 5),
            ink(corner, INKY, 24, opacity=.55), ink(corner, MOON, 12))), label, transform=f'translate({x} {y})'), display='none')


def impact(silhouette):
    """Two drawings without a single grey: light against ink, then ink against red."""
    blow = keyed('transform', {IMPACT: 1.02, TITLE: 1.12}, 'scale')
    drawings = ''
    for start, end, paper, line, seed in ((IMPACT, IMPACT + .09, '#fff6dc', INK, 4), (IMPACT + .09, TITLE, CRIMSON, '#fff6dc', 9)):
        figure = halved(tag('path', d=silhouette, id='caught') if start == IMPACT else tag('use', href='#caught'))
        drawings += group(visible((start, end)), fill(rect(0, 0, WIDTH, HEIGHT), paper), fill(rays(AIM, 44, 420, 1500, 46, 1., seed), line),
                          about(AIM, blow, figure, fill=INK, stroke=INK, stroke_width=5, stroke_linejoin='round'), display='none')
    return drawings


def popped(point, start, large, *parts):
    """Something that arrives from right in front of our eyes and settles with a small bounce."""
    size = {start: large, start + .15: .96, start + .22: 1.03, start + .3: 1}
    return group(visible((start, LOOP)), about(point, keyed('transform', size, 'scale'), *parts), display='none')


def title():
    t = np.linspace(TITLE, SWITCH + .1, 49)
    eye = glide(t, {TITLE: (3.0, -14.4, -4.4), TITLE + 1.2: (4.1, -14.1, -4.1), t[-1]: (5.4, -13.7, -3.6)})
    lens = Lens(len(t), eye, (.1, 0, 0), centre=(790, 440))
    pieces = []
    for draw in (words.bug, words.hunter, words.signboard):
        shot = Shot(lens)
        draw(shot)
        pieces.append(halved(''.join(once(shape, t) for shape in shot.shapes)))
    sun = keyed('transform', {TITLE: .3, TITLE + .14: 1.06, TITLE + .24: 1}, 'scale')
    shake = keyed('transform', {TITLE + .14: '0 0', TITLE + .17: '-13 9', TITLE + .22: '9 -7', TITLE + .28: '-5 4', TITLE + .34: '0 0',
                                TITLE + .5: '0 0', TITLE + .53: '10 6', TITLE + .58: '-6 -4', TITLE + .64: '0 0'}, 'translate')
    return ''.join([
        fill(rect(0, 0, WIDTH, HEIGHT), '#1a1346'),
        group(group(keyed('transform', {TITLE: 0, SWITCH: 14}, 'rotate'), fill(rays((0, 0), 26, 0, 1250, 150), '#241b62')), transform='translate(980 410)'),
        group(group(sun, fill(oval(0, 0, 352), '#e8244f')), transform='translate(980 410)'),
        group(shake, popped((760, 330), TITLE, 2.6, pieces[0]), popped((760, 640), TITLE + .36, 2.6, pieces[1]), popped((1460, 380), TITLE + .74, 2.2, pieces[2]))])


def channel_change():
    """The monitor goes back to the hunt in three drawings."""
    bars = ((0, 150, '#3fe0d0'), (190, 60, '#ffffff'), (330, 210, '#e8244f'), (600, 40, '#3fe0d0'), (700, 164, '#1a1346'))
    drawings = ''
    for i, shift in enumerate((0, 260, -170)):
        stripes = ''.join(fill(rect(0, (y + shift) % HEIGHT, WIDTH, high), colour) for y, high, colour in bars)
        drawings += group(visible((SWITCH - .12 + i * .06, SWITCH - .06 + i * .06)), fill(rect(0, 0, WIDTH, HEIGHT), INKY), stripes, display='none')
    return drawings


def world(weeks):
    """Everything that happens behind the glass in one loop."""
    run, caught = chase(weeks)
    return ''.join([
        group(visible((0, INSIDE + .05), (SWITCH, LOOP)), hunt(weeks, True)),
        group(visible((INSIDE, IMPACT)), run, aim(), display='none'), report(), impact(caught),
        group(visible((TITLE, SWITCH)), title(), display='none'), channel_change()])
