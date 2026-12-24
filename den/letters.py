from functools import cache
from pathlib import Path

from fontTools.pens.basePen import BasePen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont


class Loops(BasePen):
    """Collects outlines as closed polygons."""
    def __init__(self, glyphs, bends=5):
        super().__init__(glyphs)
        self.loops, self.bends = [], bends

    def _moveTo(self, point):
        self.loops.append([point])

    def _lineTo(self, point):
        if point != self.loops[-1][0]:
            self.loops[-1].append(point)

    def _curveToOne(self, b, c, d):
        a = self._getCurrentPoint()
        for i in range(1, self.bends + 1):
            t, u = i / self.bends, 1 - i / self.bends
            self._lineTo(tuple(u ** 3 * p + 3 * u * u * t * q + 3 * u * t * t * r + t ** 3 * s for p, q, r, s in zip(a, b, c, d)))


class Face:
    def __init__(self, name):
        font = TTFont(Path(__file__).with_name('fonts') / f'{name}.ttf')
        self.glyphs, self.names = font.getGlyphSet(), font.getBestCmap()
        self.units = font['head'].unitsPerEm

    def width(self, text, size, gap=0):
        return sum(self.glyphs[self.names[ord(c)]].width for c in text) * size / self.units + gap * (len(text) - 1)

    def outline(self, text, x, y, size, anchor=0., gap=0., digits=1):
        """Text as one path. An anchor of 0 starts at x, .5 centres on it and 1 ends there."""
        x -= anchor * self.width(text, size, gap)
        scale = size / self.units
        pen = SVGPathPen(self.glyphs, ntos=lambda v: f'{v:.{digits}f}'.rstrip('0').rstrip('.'))
        for character in text:
            glyph = self.glyphs[self.names[ord(character)]]
            glyph.draw(TransformPen(pen, (scale, 0, 0, -scale, x, y)))
            x += glyph.width * scale + gap
        return pen.getCommands()

    def loops(self, text, x, y, size, gap=0.):
        """The same text as polygons for each letter, with y pointing up."""
        scale = size / self.units
        for character in text:
            glyph, pen = self.glyphs[self.names[ord(character)]], Loops(self.glyphs)
            glyph.draw(TransformPen(pen, (scale, 0, 0, scale, x, y)))
            yield pen.loops
            x += glyph.width * scale + gap


@cache
def face(name):
    return Face(name)
