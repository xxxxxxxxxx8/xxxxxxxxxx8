"""BUG HUNTER in solid letters, with its Japanese reading on a signboard."""
import numpy as np

from beetle.geometry import unit

from .letters import face
from .palette import *

LEFT, WIDE, GAP, DEEP, CAP = -6.45, 11.8, .30, 1.5, .727
UNDER, UPPER, SIDE, SIDE_DIM = '#150c38', '#9f8bf0', '#6246b8', '#3b2784'
BIG, SMALL = (WIDE / face('title').width(word, 1) for word in ('BUG', 'HUNTER'))
HIGH = CAP * (BIG + SMALL) + GAP
LOW = -HIGH / 2


def corners(loop, y):
    return np.array([(x, y, z) for x, z in loop])


def walls(shot, loops):
    """The sides of a letter. Neighbouring strips that face the same way are joined."""
    for loop in loops:
        ring = np.array(loop)
        step = np.roll(ring, -1, 0) - ring
        facing = unit(np.stack([-step[:, 1], step[:, 0]], -1))
        looks = [UPPER if z > .6 else UNDER if z < -.6 else SIDE_DIM if z < -.2 else SIDE for _, z in facing]
        start = next((i for i in range(len(ring)) if looks[i] != looks[i - 1]), 0)
        order = [(start + i) % len(ring) for i in range(len(ring))]
        runs = []
        for i in order:
            if runs and looks[runs[-1][-1]] == looks[i]:
                runs[-1].append(i)
            else:
                runs.append([i])
        for run in runs:
            edge = ring[run + [(run[-1] + 1) % len(ring)]]
            normal = np.array([facing[run].mean(0)[0], 0, facing[run].mean(0)[1]])
            middle = np.array([edge[:, 0].mean(), 0, edge[:, 1].mean()])
            seen = ((shot.lens.eye - middle) @ normal) > 0
            yield seen, looks[run[0]], np.concatenate([corners(edge, -DEEP / 2), corners(edge[::-1], DEEP / 2)])


def solid(shot, letters, front):
    pieces = [piece for loops in letters for piece in walls(shot, loops)]
    for seen, colour, points in sorted(pieces, key=lambda p: (p[1] != UNDER, p[1] == SIDE)):
        if seen.any():
            shot.flat(points, colour, when=seen, seam=True)
    loops = [loop for letter in letters for loop in letter]
    shot.flat(np.concatenate([corners(loop, -DEEP / 2) for loop in loops]), front, [len(loop) for loop in loops])


def bug(shot):
    solid(shot, list(face('title').loops('BUG', LEFT, LOW + CAP * SMALL + GAP, BIG)), MOON)


def hunter(shot):
    solid(shot, list(face('title').loops('HUNTER', LEFT, LOW, SMALL)), MOON)


def signboard(shot, left=LEFT + WIDE + .32, low=LOW, high=HIGH, wide=1.02):
    """The Japanese reading runs down the board, so the long vowel mark stands upright."""
    right, near, far = left + wide, -DEEP / 2 - .25, DEEP / 2 - .4
    for colour, face_ in (('#4a0d3a', [(left, near, low), (left, far, low), (left, far, low + high), (left, near, low + high)]),
                          ('#2a0a30', [(left, near, low), (right, near, low), (right, far, low), (left, far, low)]),
                          ('#4a0d3a', [(right, near, low), (right, far, low), (right, far, low + high), (right, near, low + high)]),
                          (CRIMSON, [(left, near, low), (right, near, low), (right, near, low + high), (left, near, low + high)])):
        shot.flat(face_, colour)
    size, loops = high / 6.45, []
    for i, kana in enumerate('バグハンター'):
        middle = np.array([(left + right) / 2, low + high - (i + .72) * size * 1.03])
        glyph = next(face('title').loops(kana, 0, 0, size))
        points = np.concatenate([np.array(loop) for loop in glyph])
        centre = (points.min(0) + points.max(0)) / 2
        for loop in glyph:
            loop = np.array(loop) - centre
            loop = np.stack([-loop[:, 1], loop[:, 0]], -1) if kana == 'ー' else loop
            loops.append(corners(loop + middle, near - .01))
    shot.flat(np.concatenate(loops), '#fff6dc', [len(loop) for loop in loops])
