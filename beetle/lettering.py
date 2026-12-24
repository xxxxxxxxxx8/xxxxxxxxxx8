import math

import numpy as np

from .geometry import every_pose, rotate, rotation
from .motion import LOOP, TIME

GAP, DEPTH, LARGEST, ROOM = .62, 2.3, .1185, 5.3

# Each letter is its width, its outline and then its holes, on a grid seven units high.
LETTERS = {
    ' ': (1.8, []),
    'B': (5.1, [[(0, 0), (3.75, 0), (5.1, 1.35), (5.1, 2.95), (4.55, 3.5), (5.1, 4.05), (5.1, 5.65), (3.75, 7), (0, 7)],
                [(1.75, 1.55), (1.75, 2.75), (2.9, 2.75), (3.35, 2.35), (3.35, 1.95), (2.9, 1.55)],
                [(1.75, 4.25), (1.75, 5.45), (2.9, 5.45), (3.35, 5.05), (3.35, 4.65), (2.9, 4.25)]]),
    'E': (4.6, [[(0, 0), (4.6, 0), (4.6, 1.6), (1.75, 1.6), (1.75, 2.75), (4.1, 2.75), (4.1, 4.25), (1.75, 4.25),
                 (1.75, 5.4), (4.6, 5.4), (4.6, 7), (0, 7)]]),
    'G': (5.3, [[(1.35, 0), (3.95, 0), (5.3, 1.35), (5.3, 3.8), (2.9, 3.8), (2.9, 2.45), (3.55, 2.45), (3.55, 2.27),
                 (2.93, 1.65), (2.37, 1.65), (1.75, 2.27), (1.75, 4.73), (2.37, 5.35), (2.93, 5.35), (3.55, 4.73),
                 (5.3, 4.73), (5.3, 5.65), (3.95, 7), (1.35, 7), (0, 5.65), (0, 1.35)]]),
    'H': (5.3, [[(0, 0), (1.75, 0), (1.75, 2.7), (3.55, 2.7), (3.55, 0), (5.3, 0), (5.3, 7), (3.55, 7), (3.55, 4.35),
                 (1.75, 4.35), (1.75, 7), (0, 7)]]),
    'N': (5.5, [[(0, 0), (1.75, 0), (1.75, 3.75), (3.7, 0), (5.5, 0), (5.5, 7), (3.75, 7), (3.75, 3.25), (1.8, 7),
                 (0, 7)]]),
    'R': (5.3, [[(0, 0), (1.75, 0), (1.75, 2.35), (2.35, 2.35), (3.3, 0), (5.3, 0), (3.88, 2.62), (5.3, 3.9),
                 (5.3, 5.65), (3.95, 7), (0, 7)],
                [(1.75, 3.85), (1.75, 5.4), (2.93, 5.4), (3.55, 4.78), (3.55, 4.47), (2.93, 3.85)]]),
    'T': (5.0, [[(1.62, 0), (3.38, 0), (3.38, 5.35), (5, 5.35), (5, 7), (0, 7), (0, 5.35), (1.62, 5.35)]]),
    'U': (5.3, [[(1.35, 0), (3.95, 0), (5.3, 1.35), (5.3, 7), (3.55, 7), (3.55, 2.27), (2.93, 1.65), (2.37, 1.65),
                 (1.75, 2.27), (1.75, 7), (0, 7), (0, 1.35)]]),
}


def draw_name(stage, name):
    missing = sorted(set(name) - set(LETTERS))
    if missing:
        raise SystemExit(f'No shape for {" ".join(missing)} yet. Add it to LETTERS in lettering.py.')

    letters = [LETTERS[character] for character in name]
    length = sum(width for width, _ in letters) + GAP * (len(letters) - 1)
    size = min(LARGEST, ROOM / length)
    left = -length / 2
    fronts, walls = [], {}
    for width, loops in letters:
        for loop in loops:
            front = [(left + x, -DEPTH / 2, z - 3.5) for x, z in wound(loop, is_hole=loop is not loops[0])]
            fronts.append(front)
            for a, b in zip(front, front[1:] + front[:1]):
                facing = round(math.degrees(math.atan2(a[0] - b[0], b[2] - a[2])) / 30) % 12
                walls.setdefault(facing, []).extend([a, (a[0], DEPTH / 2, a[2]), (b[0], DEPTH / 2, b[2]), b])
        left += width + GAP

    for facing in sorted(walls, key=lambda k: math.sin(math.radians(k * 30))):
        stage.walls(placed(walls[facing], size))
    stage.flat('name', placed(sum(fronts, []), size), [len(front) for front in fronts])


def wound(loop, is_hole):
    p = np.array(loop, float)
    q = np.roll(p, -1, 0)
    clockwise = (p[:, 0] * q[:, 1] - q[:, 0] * p[:, 1]).sum() < 0
    return p[::-1] if clockwise != is_hole else p


def placed(points, size):
    swing = rotation('z', np.radians(9) * np.sin(2 * np.pi * (TIME / LOOP + .02)))
    nod = rotation('x', np.radians(-9) + np.radians(1.6) * np.sin(4 * np.pi * TIME / LOOP))
    return rotate(swing @ nod, every_pose(np.asarray(points, float) * size)) + np.array([0, -3.05, .54])
