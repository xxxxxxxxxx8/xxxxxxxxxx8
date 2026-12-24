"""Paints a still drawing into a PNG, for places that show no animation. It knows only what the den uses: groups, paths and clip paths."""
import re
import struct
import zlib
from xml.etree import ElementTree

import numpy as np
from fontTools.svgLib.path import parse_path

from .letters import Loops
from .pen import HEIGHT, WIDTH


class Lines(Loops):
    """Collects open lines, too, and remembers which ones are closed."""
    def __init__(self):
        super().__init__(None, 9)
        self.closed = []

    def _moveTo(self, point):
        super()._moveTo(point)
        self.closed.append(False)

    def _lineTo(self, point):
        self.loops[-1].append(point)

    def _closePath(self):
        self.closed[-1] = True


def cuts(start, end):
    """For every edge, the places on its way where a coordinate is a whole number."""
    low, high = np.floor(np.minimum(start, end)), np.ceil(np.maximum(start, end))
    count = np.maximum(0, high - low - 1).astype(int)
    edge = np.repeat(np.arange(len(start)), count)
    nth = np.arange(len(edge)) - np.repeat(np.cumsum(count) - count, count)
    return edge, (low[edge] + 1 + nth - start[edge]) / (end - start)[edge]


def coverage(loops):
    """Where the loops lie and how much of each pixel there is inside them. Every edge adds its area to the pixels it crosses, and a sum along the row fills the rest."""
    start = np.concatenate(loops)
    end = np.concatenate([np.roll(loop, -1, 0) for loop in loops])
    left, top = np.clip(np.floor(start.min(0)), 0, (WIDTH, HEIGHT)).astype(int)
    right, low = np.clip(np.ceil(start.max(0)), 0, (WIDTH, HEIGHT)).astype(int)
    wide, high = right - left, low - top
    edges, ways = zip(*(cuts(start[:, k], end[:, k]) for k in (0, 1)))
    each = np.arange(len(start))
    edge, way = np.concatenate([each, *edges, each]), np.concatenate([0 * each, *ways, 0 * each + 1])
    order = np.lexsort((way, edge))
    edge, way = edge[order], way[order, None]
    at = start[edge] + way * (end - start)[edge] - (left, top)
    same = edge[1:] == edge[:-1]
    fall, (x, y) = (at[1:, 1] - at[:-1, 1])[same], ((at[1:] + at[:-1]) / 2)[same].T
    seen = (y > 0) & (y < high) & (fall != 0)
    x, row, fall = np.clip(x[seen], 0, wide), y[seen].astype(int), fall[seen]
    column = x.astype(int)
    pixel = row * (wide + 2) + column
    area = np.bincount(np.concatenate([pixel, pixel + 1]), np.concatenate([fall * (column + 1 - x), fall * (x - column)]), high * (wide + 2))
    inside = np.minimum(1, np.abs(np.cumsum(area.reshape(high, wide + 2), 1)))
    return (slice(top, low), slice(left, right)), inside[:, :wide, None]


def brushed(lines, closed, half):
    """The same for a line with round ends and corners: a pixel belongs to it as far as its middle lies close enough."""
    points = np.concatenate(lines)
    (left, top), (right, low) = (np.clip(edge, 0, (WIDTH, HEIGHT)).astype(int) for edge in (points.min(0) - half - 1, points.max(0) + half + 2))
    inside = np.zeros((low - top, right - left))
    for line, ends_meet in zip(lines, closed):
        for a, b in zip(line, [*line[1:], line[0]] if ends_meet else line[1:]):
            (x0, y0), (x1, y1) = (np.clip(edge - (left, top), 0, (right - left, low - top)).astype(int) for edge in (np.minimum(a, b) - half - 1, np.maximum(a, b) + half + 2))
            y, x = np.ogrid[y0:y1, x0:x1]
            x, y, (dx, dy) = x + left + .5 - a[0], y + top + .5 - a[1], b - a
            way = np.clip((x * dx + y * dy) / max(dx * dx + dy * dy, 1e-9), 0, 1)
            near = np.clip(half + .5 - np.hypot(x - way * dx, y - way * dy), 0, min(1, 2 * half))
            np.maximum(inside[y0:y1, x0:x1], near, inside[y0:y1, x0:x1])
    return (slice(top, low), slice(left, right)), inside[..., None]


class Painter:
    def __init__(self):
        self.canvas = np.zeros((HEIGHT, WIDTH, 3))
        self.clips = {}

    def lines(self, d, matrix):
        pen = Lines()
        parse_path(d, pen)
        return [np.array(loop, float) @ matrix[:2, :2].T + matrix[:2, 2] for loop in pen.loops], pen.closed

    def over(self, colour, area, opacity=1.):
        digits = colour[1:] if len(colour) == 7 else ''.join(2 * digit for digit in colour[1:])
        place, inside = area
        self.canvas[place] += (np.array([int(digits[i:i + 2], 16) for i in (0, 2, 4)]) - self.canvas[place]) * inside * opacity

    def draw(self, element, matrix):
        for kind, values in re.findall(r'(\w+)\(([^)]*)\)', element.get('transform', '')):
            x, y = (list(map(float, values.replace(',', ' ').split())) + [None])[:2]
            step = [[x, 0, 0], [0, x if y is None else y, 0]] if kind == 'scale' else [[1, 0, x], [0, 1, y or 0]]
            matrix = matrix @ np.array([*step, [0, 0, 1]])
        name, clip, before = element.tag.rsplit('}')[-1], self.clips.get(element.get('clip-path')), None
        if name == 'clipPath':
            self.clips[f'url(#{element.get("id")})'] = coverage(self.lines(element[0].get('d'), matrix)[0])
            return
        if clip:
            before = self.canvas.copy()
        if name == 'path':
            lines, closed = self.lines(element.get('d'), matrix)
            if element.get('fill') != 'none':
                self.over(element.get('fill'), coverage(lines), float(element.get('opacity', 1)))
            if element.get('stroke'):
                self.over(element.get('stroke'), brushed(lines, closed, float(element.get('stroke-width')) * matrix[0, 0] / 2), float(element.get('opacity', 1)))
        for child in element:
            self.draw(child, matrix)
        if clip:
            place, inside = clip
            before[place] += (self.canvas[place] - before[place]) * inside
            self.canvas = before


def png(pixels):
    """A PNG with 256 colours, chosen one by one: the next is always the one whose absence would show most."""
    codes, place, often = np.unique(pixels.reshape(-1, 3) @ np.array([65536, 256, 1]), return_inverse=True, return_counts=True)
    colours = np.stack([codes >> 16, codes >> 8 & 255, codes & 255], -1)
    palette, nearest, miss = [], np.zeros(len(colours), np.uint8), np.full(len(colours), 1e9)
    while len(palette) < 256 and miss.any():
        palette.append(colours[(miss * often).argmax()])
        distance = ((colours - palette[-1]) ** 2).sum(1)
        nearest[distance < miss] = len(palette) - 1
        miss = np.minimum(miss, distance)
    rows = np.pad(nearest[place].reshape(pixels.shape[:2]), ((0, 0), (1, 0)))
    parts = ((b'IHDR', struct.pack('>IIBBBBB', pixels.shape[1], pixels.shape[0], 8, 3, 0, 0, 0)), (b'PLTE', np.array(palette, np.uint8).tobytes()),
             (b'IDAT', zlib.compress(rows.tobytes(), 9)), (b'IEND', b''))
    return b'\x89PNG\r\n\x1a\n' + b''.join(struct.pack('>I', len(body)) + kind + body + struct.pack('>I', zlib.crc32(kind + body)) for kind, body in parts)


def photograph(drawing):
    painter = Painter()
    painter.draw(ElementTree.fromstring(drawing), np.eye(3))
    return png(np.rint(painter.canvas).astype(int))
