"""The cat on the window sill."""
import math

from .clock import FOUND, HOME, keyed, visible
from .palette import *
from .pen import curve, fill, group, ink, oval, read, tag

FUR, FUR_LIT, FUR_SHADE, MOONLIT = '#17122f', '#1f1940', '#0b0819', '#a9b4ff'
SEAT = X, Y = 292, 486
FIGURE = ('-47,-196! -38,-176 -30,-164! 0,-170 30,-164! 38,-178 49,-194! 52,-160 48,-132 38,-110 34,-98! 50,-76 58,-44 60,-16 56,0! '
          '-56,0! -60,-16 -58,-46 -50,-76 -34,-98! -40,-112 -48,-134 -51,-162')
TAIL = '50,-10 64,-2 72,18 70,48 58,78 60,104 74,116'
EYES = '-31,-134! -24,-143 -14,-141 -8,-130! -16,-124 -26,-126', '8,-130! 14,-141 24,-143 31,-134! 26,-126 16,-124'


def tail(turn=0.):
    """The swing runs down the tail as a wave, so its tip comes last."""
    return curve([(x + 19 * (i / 6) ** 1.4 * math.sin(2 * math.pi * turn - i * .55), y) for i, (x, y, _) in enumerate(read(TAIL))], False, at=SEAT)


def cat(live):
    def part(text, colour, **more):
        return fill(curve(text, at=SEAT), colour, **more)

    sway = [tag('animate', attributeName='d', values=';'.join(tail(i / 8) for i in range(9)), dur='4s', repeatCount='indefinite')] if live else []
    look = [keyed('transform', {FOUND + .25: '0 0', FOUND + .33: '4 -1', HOME: '4 -1', HOME + .2: '0 0'}, 'translate')] if live else []
    whiskers = ''.join(curve(line, False, at=SEAT, flip=flip) for line in ('-34,-118 -52,-122 -66,-118', '-33,-112 -50,-111 -62,-104') for flip in (False, True))
    return group(
        group(*(tag('path', *sway, d=tail(), fill='none', stroke=colour, stroke_width=wide, stroke_linecap='round') for colour, wide in ((MOONLIT, 17), (FUR, 13))), id='tail'),
        group(
            fill(curve(FIGURE, at=(X - 2, Y - 3)), MOONLIT), fill(curve(FIGURE, at=(X + 3, Y - 1)), TEAL), part(FIGURE, FUR),
            part('-44,-184! -36,-170 -28,-160! -38,-150 -44,-158', '#5b2f63'), part('46,-183! 38,-170 29,-160! 38,-150 44,-158', '#5b2f63'),
            part('-34,-98! 0,-84 34,-98! 26,-60 22,-30 24,0! -24,0! -22,-30 -26,-60', FUR_LIT), part('-3,-58! 3,-58! 4,-30 4,0! -4,0! -4,-30', FUR_SHADE),
            part('-34,-99! 0,-86 34,-99! 33,-90! 0,-76 -33,-90!', CRIMSON), fill(oval(X, Y - 76, 6.5), AMBER),
            *(part(eye, AMBER) for eye in EYES), part('-4,-119! 4,-119! 0,-114!', '#d77a8f'), ink(whiskers, '#8d8bd0', 1.3), id='sitting'),
        group(*look, fill(oval(X - 18, Y - 133, 2.8, 7.5) + oval(X + 18, Y - 133, 2.8, 7.5), FUR_SHADE), fill(oval(X - 21, Y - 137, 1.9) + oval(X + 15, Y - 137, 1.9), '#ffffff')),
        group(visible((2.1, 2.24), (15.86, 15.98)), *(tag('path', d=curve(eye, at=SEAT), fill=FUR, stroke=FUR, stroke_width=2) for eye in EYES), display='none') if live else '', id='cat')
