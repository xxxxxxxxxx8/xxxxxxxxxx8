"""The cut-in: the hunter turns around, opens the eyes and holds still for a moment."""
import random

from .clock import *
from .face import BANGS, LINE, SIDES, SKIN, SKIN_DIM, brows, eyes, phones, skin
from .hunter import strands
from .letters import face
from .palette import *
from .pen import HEIGHT, WIDTH, about, curve, fill, group, oval, rect, tag

TURNED, OPENED, STILL, OVER = CUT_IN + .34, CUT_IN + .54, CUT_IN + .8, CUT_OUT - .15


def opening(half):
    """The corners of the slanted band, which is twice `half` high."""
    return f'M-20 {466 - half}L1620 {369 - half}V{369 + half}L-20 {466 + half}z'


def band(**look):
    heights = {CUT_IN: 0, CUT_IN + .06: 4, CUT_IN + .14: 240, CUT_IN + .21: 220, OVER: 220, OVER + .05: 232, CUT_OUT: 0}
    return tag('path', keyed('d', {at: opening(half) for at, half in heights.items()}), d=opening(220), **look)


def streaks(seed, colour, count, thick):
    pick, out = random.Random(seed), ''
    for _ in range(count):
        x, y, long, half = pick.uniform(-300, 1400), pick.uniform(90, 760), pick.uniform(300, 1000), pick.uniform(2, thick)
        out += f'M{x:.0f} {y:.0f}l{long * .8:.0f}-{half:.0f} {long * .2:.0f} {half:.0f}-{long * .2:.0f} {half:.0f}z'
    return fill(out, colour)


def speed():
    """Three drawings take turns, twelve in a second, and stop as soon as the eyes are open."""
    spans = [[], [], []]
    for start, end in ((CUT_IN, STILL), (OVER, CUT_OUT)):
        for i in range(round((end - start) * 12)):
            spans[(i + 1) % 3].append((start + i / 12, min(end, start + (i + 1) / 12)))
    spans[0].append((STILL, OVER))
    return group(*(group(visible(*sorted(when)), streaks(k + 3, '#8a0f33', 22, 13), streaks(k + 9, '#ff5470', 12, 7), display='none') for k, when in enumerate(spans)),
                 transform='rotate(-3.4 800 420)')


SMEAR = ((240, 160, 1180, 60, HAIR_SHADE), (292, 90, 1360, 92, HAIR), (366, 30, 1440, 104, HAIR), (470, 300, 1330, 104, SKIN),
         (430, 180, 1560, 66, HAIR_LIT), (545, 210, 1290, 76, SKIN_DIM), (500, 20, 660, 96, NIGHT), (496, 60, 560, 26, CRIMSON), (604, 110, 1250, 82, HAIR), (662, 240, 1100, 46, HAIR_SHADE))


def smear(shift):
    """The turn of the head is too fast to see, so it is only strokes of colour."""
    return group(*(fill(curve(f'{x + shift * (i % 3 - 1)},{y}! {(x + end) / 2},{y - thick / 2} {end + shift * (i % 2)},{y - 8}! {(x + end) / 2},{y + thick / 2}'), colour)
                   for i, (y, x, end, thick, colour) in enumerate(SMEAR)), transform='rotate(-3.4 800 420)')


def portrait():
    def swing(far):
        return keyed('transform', {TURNED: far, TURNED + .1: -.6 * far, TURNED + .2: .3 * far, TURNED + .3: -.1 * far, STILL - .06: 0}, 'skewX')

    lids = keyed('transform', {OPENED: '1 .05', OPENED + .06: '1 1.14', OPENED + .13: '1 1'}, 'scale')
    frown = keyed('transform', {OPENED: '0 20', OPENED + .06: '0 -9', OPENED + .13: '0 0'}, 'translate')
    glint = keyed('transform', {OPENED + .1: 0, OPENED + .17: 1, STILL + .1: 0}, 'scale')
    star = fill('M0-92Q7-7 92 0 7 7 0 92-7 7-92 0-7-7 0-92z', '#ffffff')
    closed = group(visible((TURNED, OPENED + .02)), fill(curve('552,452! 610,482 690,496 800,484! 716,508 616,500') + curve('932,484! 1010,494 1070,480 1128,446! 1084,498 1010,508'), LINE), display='none')
    return group(about((800, 90), swing(9), strands(SIDES)), phones(), skin(), about((800, 470), lids, eyes()), closed, group(frown, brows()),
                 about((800, 90), swing(14), strands(BANGS)), about((664, 418), glint, group(star, transform='translate(664 418) rotate(12)')))


def shout():
    """The hunter thinks: found it."""
    size, x, y = 96, 1500, 178
    glyphs = ''.join(face('title').outline(kana, x - size / 2, y + (i + .88) * size * 1.03, size) for i, kana in enumerate('見つけた'))
    arrive = keyed('transform', {STILL - .16: 1.9, STILL - .06: .94, STILL: 1}, 'scale')
    return group(visible((STILL - .16, CUT_OUT)), about((x, y + 2 * size), arrive, fill(glyphs, MOON, stroke=INK, stroke_width=18, stroke_linejoin='round', paint_order='stroke')), display='none')


def cut_in():
    dim = keyed('opacity', {CUT_IN: 0, CUT_IN + .1: .66, OVER: .66, CUT_OUT: 0})
    lean = keyed('transform', {CUT_IN: '14 0', TURNED - .1: '-52 6'}, 'translate')
    arrive = keyed('transform', {TURNED: '-190 6', TURNED + .08: '-54 0', TURNED + .16: '-70 0', OVER: '-70 0', CUT_OUT: '330 -20'}, 'translate')
    back = tag('use', href='#hairdo', transform='translate(800 440) scale(2.2) translate(-716 -380)')
    return group(visible((CUT_IN, CUT_OUT)), fill(rect(0, 0, WIDTH, HEIGHT), '#070518', opacity=0).replace('/>', f'>{dim}</path>'), tag('clipPath', band(), id='band'), group(
        fill(rect(0, 0, WIDTH, HEIGHT), '#b3173f'), speed(),
        group(visible((CUT_IN, TURNED - .1)), group(lean, back), display='none'),
        group(visible((TURNED - .1, TURNED - .05)), smear(60), display='none'), group(visible((TURNED - .05, TURNED)), smear(-90), display='none'),
        group(visible((TURNED, CUT_OUT)), group(arrive, portrait()), display='none'), shout(), clip_path='url(#band)'),
        band(fill='none', stroke=INK, stroke_width=26), band(fill='none', stroke=MOON, stroke_width=7), display='none')
