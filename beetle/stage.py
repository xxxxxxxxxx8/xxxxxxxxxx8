from dataclasses import dataclass

import numpy as np

from .colour import SHELL, shade
from .geometry import project, screen_area, unit
from .motion import POSES, SAMPLE, TICKS

SHORTEST = 4


@dataclass
class Shape:
    look: str
    points: np.ndarray
    sizes: list
    visible: list
    tolerance: float
    colour: np.ndarray | None = None


def visible_spans(size, slot=None):
    ticks = np.arange(TICKS + 1)
    on = np.interp(ticks, SAMPLE, size) > 0
    if slot is not None:
        on &= np.interp(ticks, SAMPLE, slot.astype(float)) >= .5
    marks = [0, *(np.flatnonzero(np.diff(on)) + 1).tolist(), TICKS]
    spans = []
    for start, end in zip(marks, marks[1:]):
        if on[start] and end > start:
            if spans and start - spans[-1][1] < SHORTEST:
                spans[-1][1] = end
            else:
                spans.append([start, end])
    return [span for span in spans if span[1] - span[0] >= SHORTEST]


class Stage:
    def __init__(self):
        self.shapes = []

    def flat(self, look, points, sizes=None, slot=None, tolerance=1.4, two_sided=True):
        q = project(points)
        size = np.ones(POSES) if two_sided else screen_area(q)
        self.shapes.append(Shape(look, q, sizes or [q.shape[1]], visible_spans(size, slot), tolerance))

    def solid(self, points, faces, stops, slot=None, **light):
        screen = project(points)
        for face in map(list, faces):
            p, q = points[:, face], screen[:, face]
            normal = sum(np.cross(p[:, k] - p[:, 0], p[:, k + 1] - p[:, 0]) for k in range(1, len(face) - 1))
            colour = shade(stops, unit(normal), p.mean(1), **light)
            self.shapes.append(Shape('facet', q, [len(face)], visible_spans(screen_area(q), slot), 1.7, colour))

    def walls(self, quads):
        p = quads.reshape(POSES, -1, 4, 3)
        screen = project(p)
        front = screen_area(screen) > 0
        if front.any():
            normal = unit(np.cross(p[:, :, 1] - p[:, :, 0], p[:, :, 2] - p[:, :, 0]))
            colour = shade(SHELL, normal, p.mean(2), ambient=.36, shine=.25).mean(1)
            screen = np.where(front[..., None, None], screen, screen[:, :, :1])
            spans = visible_spans(np.where(front.any(1), 1., -1.))
            self.shapes.append(Shape('wall', screen.reshape(POSES, -1, 2), [4] * p.shape[1], spans, 1.6, colour))
