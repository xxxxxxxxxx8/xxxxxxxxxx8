"""Flat insects seen from above, for the frames, the jars and the back of the hoodie."""
from .pen import curve, fill, ink, mirrored

SHELL = '0,-14! 13,-14 24,-3 25,16 17,38 0,51!'
CHEST = '0,-33! 13,-32 23,-25 22,-15 10,-11 0,-10!'
HEAD = '0,-46! 8,-46 14,-40 11,-31 0,-29!'
JAW = '4,-44! 17,-50 21,-62 13,-76 3,-82! 10,-70 11,-61 5,-58! 9,-54 6,-49'
LEGS = '17,-24 34,-33 42,-49', '22,-3 42,-6 55,5', '20,14 38,24 46,45'


def both(text, **where):
    points = [tuple(float(v) for v in point.rstrip('!').split(',')) for point in text.split()]
    return curve(text, False, **where) + curve([(-x, y) for x, y in points], False, **where)


def thick(width, size):
    return round(width * (min(size) if isinstance(size, tuple) else size), 1)


def stag(at, size, shell, chest, legs, seam=None, turn=0):
    where = dict(at=at, size=size, turn=turn)
    whole = ''.join(curve(mirrored(part), **where) for part in (CHEST, HEAD))
    parts = [ink(''.join(both(leg, **where) for leg in LEGS), legs, thick(5, size)),
             fill(curve(JAW, **where) + curve(JAW, flip=True, **where) + whole, chest),
             fill(curve(mirrored(SHELL), **where), shell)]
    if seam:
        parts.append(ink(curve('0,-12 0,48', False, **where), seam, thick(3, size)))
    return ''.join(parts)


def jewel(at, size, shell, light, legs, turn=0):
    where = dict(at=at, size=size, turn=turn)
    return ''.join([
        ink(''.join(both(leg, **where) for leg in ('12,-22 27,-34', '15,-2 32,2', '13,14 28,30')), legs, thick(4, size)),
        ink(both('4,-46 12,-60 22,-66', **where), legs, thick(2.5, size)),
        fill(curve(mirrored('0,-52! 9,-50 13,-40 17,-22 18,8 11,38 0,52!'), **where), shell),
        fill(curve('4,-22 11,-20 11,10 6,34 4,10', **where) + curve('-4,-22 -11,-20 -11,10 -6,34 -4,10', **where), light),
        ink(curve('-14,-26 0,-24 14,-26', False, **where), legs, thick(2.5, size))])


def moth(at, size, wing, band, body, spot, turn=0):
    where = dict(at=at, size=size, turn=turn)
    def pair(text):
        return curve(text, **where) + curve(text, flip=True, **where)
    return ''.join([
        fill(pair('4,4! 30,2 48,20 44,42 30,50! 22,40 10,30 3,14!'), band),
        fill(pair('3,-14! 22,-40 58,-54 70,-46! 62,-22 52,2 30,10 4,4!'), wing),
        fill(pair('30,-37 58,-49! 63,-44! 50,-22 40,-2 34,3! 36,-12'), band),
        fill(pair('28,-20 33,-26 39,-21 34,-14') + pair('24,20 29,16 33,22 28,27'), spot),
        fill(curve(mirrored('0,-22! 6,-19 6,0 5,20 0,32!'), **where), body),
        ink(both('2,-21 10,-34 20,-38', **where), body, thick(2.5, size))])

