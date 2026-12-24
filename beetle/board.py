import numpy as np

from .geometry import every_pose, turned
from .motion import APART, DAYS, PITCH, POSES, TRAVEL, WEEKS, ease

HALF = PITCH * .43
END = ((WEEKS - 1) / 2 - .22) * PITCH
WIDE = DAYS / 2 * PITCH + .10
ROWS = ((DAYS - 1) / 2 - np.arange(DAYS)) * PITCH


def strip(x0, x1, y, half):
    x0, x1 = np.broadcast_to(x0, POSES), np.broadcast_to(x1, POSES)
    low, high, floor = np.full(POSES, y - half), np.full(POSES, y + half), np.zeros(POSES)
    corners = (x0, low, floor), (x1, low, floor), (x1, high, floor), (x0, high, floor)
    return np.stack([np.stack(corner, -1) for corner in corners], 1)


def moving(x, half):
    middle = (x - TRAVEL + WEEKS * PITCH / 2) % (WEEKS * PITCH) - WEEKS * PITCH / 2
    return middle, np.clip(middle - half, -END, END), np.clip(middle + half, -END, END)


def tile(week, day):
    _, left, right = moving(week * PITCH, HALF)
    near, far = END - .35 * PITCH, END - .09 * PITCH
    left = left + (END - left) * ease(near, far, left)
    right = right - (right + END) * ease(near, far, -right)
    return strip(left, right, ROWS[day], HALF)


def gap(week):
    middle, left, right = moving((week + .5) * PITCH, PITCH / 2 - HALF)
    near, far = END - .42 * PITCH, END - .16 * PITCH
    left = left - (left + END) * ease(near, far, -middle)
    right = right + (END - right) * ease(near, far, middle)
    return strip(left, right, 0, WIDE - .10)


def draw_board(stage, levels):
    long = END + .11
    corners = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    slab = turned(every_pose([(x * long, y * WIDE, z) for z in (-.02, -.20) for x, y in corners]))
    for side in ((1, 0, 4, 5), (2, 1, 5, 6), (3, 2, 6, 7), (0, 3, 7, 4)):
        stage.flat('side', slab[:, list(side)], two_sided=False, tolerance=1)
    stage.flat('board', slab[:, :4], tolerance=1)

    def lay(look, quads):
        stage.flat(look, turned(np.concatenate(quads, 1)), [4] * len(quads), tolerance=2)

    # The most common level is laid as whole rows; only the other tiles are drawn one by one.
    common = int(np.bincount(levels.ravel(), minlength=5).argmax())
    lay(f'tile{common}', [strip(-END, END, y, HALF) for y in ROWS])
    lay('board gap', [gap(week) for week in range(WEEKS)])
    for level in set(range(5)) - {common}:
        tiles = [tile(week, day) for week, day in np.argwhere(levels == level)]
        if tiles:
            lay(f'tile{level}', tiles)

    ring = np.linspace(0, 2 * np.pi, 13)[:-1]
    spread = 1 + .16 * APART[:, None]
    for look, a, b in (('shadow soft', 1.62, .98), ('shadow', 1.30, .74)):
        x, y = (.02 + a * np.cos(ring)) * spread, b * np.sin(ring) * spread
        stage.flat(look, turned(np.stack([x, y, np.full((POSES, 12), .004)], -1)), tolerance=2)
