import math

import numpy as np

from .colour import CHEST, CORE, EYES, HOLLOW, JAW, LEG, MATT, SHELL
from .geometry import dome, every_pose, face_outward, rotate, rotation, shift, tube, turned, unit
from .motion import APART, BOB, CYCLES, GAIT, HEADING, LOOP, PITCH, POSES, TIME, WEEKS

BELLY = .43
FACING_US = np.sin(HEADING) < 0


def draw_insect(stage):
    legs(stage)
    front(stage, ~FACING_US, [jaws, head, eyes, chest])
    abdomen(stage)
    wing_cases(stage)
    front(stage, FACING_US, [chest, head, eyes, jaws])


def legs(stage):
    stride, ground, thigh, shin = WEEKS * PITCH / CYCLES, .58, .60, .74
    for side in (1, -1):
        for hip_x, foot_x, foot_y, group in ((.50, 1.22, 1.04, 0), (.00, -.22, 1.34, 1), (-.42, -1.20, 1.12, 0)):
            phase = (GAIT + .5 * ((group + (side < 0)) % 2)) % 1
            swing = np.clip((phase - ground) / (1 - ground), 0, 1)
            reach = stride * ground * np.where(phase < ground, .5 - phase / ground, swing ** 2 * (3 - 2 * swing) - .5)
            raised = .20 * np.where(phase < ground, 0, np.sin(np.pi * swing))
            out = .34 * APART

            hip = np.stack([np.full(POSES, hip_x), side * (.44 + out), BELLY - .05 + BOB - .10 * APART], -1)
            foot = np.stack([foot_x + reach + .10 * APART * np.sign(foot_x), side * (foot_y + out), .05 + raised], -1)
            line = foot - hip
            length = np.minimum(np.linalg.norm(line, axis=-1), (thigh + shin) * .995)
            bend = (thigh ** 2 + length ** 2 - shin ** 2) / (2 * thigh * length)
            along = unit(line)
            lift = unit(np.array([0, 0, 1.0]) - along * along[:, 2:3])
            knee = hip + thigh * (along * bend[:, None] + lift * np.sqrt(np.maximum(0, 1 - bend ** 2))[:, None])
            toe = foot + .30 * unit(line * [1, 1, 0])
            toe[:, 2] -= .03 + .06 * (raised > .02)

            for joints, radii, sides, turn in (((hip, knee), (.085, .070), 3, np.pi / 2),
                                               ((knee, foot), (.075, .040), 3, np.pi / 2),
                                               ((foot, toe), (.040, .012), 2, 0)):
                points, faces = tube(np.stack(joints, 1), radii, sides, turn)
                stage.solid(turned(points), faces, LEG, shine=.10, mirror=.38)


def front(stage, slot, parts):
    for part in parts:
        part(stage, slot)


def lifted(points, ahead, up):
    return turned(shift(every_pose(points), ahead * APART, 0, up * APART + BOB))


def chest(stage, slot):
    points, faces = dome([.13, .34, .60, .78], [.62, .69, .61, .43], [.40, .43, .37, .25],
                         [-98, -60, -24, 24, 60, 98], BELLY)
    at = lifted(points, .36, .34)
    stage.solid(at, [tuple(range(6)), tuple(range(18, 24))], HOLLOW, slot, **MATT)
    stage.solid(at, face_outward(points, faces, lambda c: np.array([c[0], 0, BELLY - .05])), CHEST, slot)


def head(stage, slot):
    points, faces = dome([.80, 1.00, 1.15], [.37, .43, .30], [.25, .23, .12],
                         [-98, -48, 0, 48, 98], BELLY - .02, flip=1)
    at = lifted(points, .74, .30)
    stage.solid(at, [tuple(range(10, 15))], HOLLOW, slot, **MATT)
    stage.solid(at, face_outward(points, faces, lambda c: np.array([min(c[0], 1.0), 0, BELLY - .1])), CHEST, slot)


def eyes(stage, slot):
    corners = (np.arange(4) + .5) * np.pi / 2
    for side in (1, -1):
        points = np.array([
            (.97 + r * math.cos(q), side * (.415 + .35 * up) + .8 * r * math.sin(q), BELLY + .065 + up)
            for r, up in ((.105, 0), (.060, .075)) for q in corners])
        faces = [(k, (k + 1) % 4, 4 + (k + 1) % 4, 4 + k) for k in range(4)] + [(4, 5, 6, 7)]
        faces = face_outward(points, faces, lambda c: np.array([.97, side * .415, BELLY + .03]))
        stage.solid(lifted(points, .74, .30), faces, EYES, slot, shine=.5, gloss=9, mirror=.9)


def jaws(stage, slot):
    bite = .10 + .09 * np.sin(2 * np.pi * TIME * 5 / LOOP) * (1 - APART) + .16 * APART
    for side in (1, -1):
        curve = np.array([(0, 0, 0), (.25, .22, .02), (.60, .33, .10), (.92, .20, .24), (1.02, -.08, .36)])
        curve = curve * [1, side, 1]
        points, faces = tube(curve, (.110, .115, .095, .070, .008), 4, np.pi / 4)
        faces = face_outward(points, faces, lambda c: curve[np.argmin(((curve - c) ** 2).sum(1))])
        at = shift(rotate(rotation('z', side * bite), every_pose(points)), 1.10 + 1.02 * APART,
                   side * (.20 + .10 * APART), BELLY + .03 + .30 * APART + BOB)
        stage.solid(turned(at), faces, JAW, slot, shine=.45)

        sway = .05 * np.sin(2 * np.pi * TIME * 4 / LOOP + side)
        feeler = every_pose([(.98, side * .36, BELLY + .10), (1.16, side * .66, BELLY + .27),
                             (1.44, side * .80, BELLY + .22), (1.58, side * .80, BELLY + .16)])
        feeler[:, 1:, 2] += sway[:, None]
        feeler[:, 2:, 0] += sway[:, None]
        at = shift(feeler, .74 * APART, 0, .30 * APART + BOB)
        stage.flat('feeler', turned(at), slot=slot, tolerance=1.3)


def abdomen(stage):
    open_now = APART > .004
    arch = np.radians([-100, -55, -18, 18, 55, 100])
    xs = [.10, -.18, -.50, -.82, -1.10, -1.34]
    widths, heights = [.44, .52, .53, .46, .33, .10], [.24, .28, .28, .25, .18, .06]
    points, faces = [], []
    for i in range(5):
        for j, x, grow in ((i, xs[i], 1), (i + 1, xs[i + 1] - .03, 1.05)):
            points += [(x, grow * widths[j] * math.sin(t), BELLY + grow * heights[j] * math.cos(t)) for t in arch]
        faces += [(12 * i + k, 12 * i + 6 + k, 12 * i + 7 + k, 12 * i + 1 + k) for k in range(5)]
    points = np.array(points)
    at = lifted(points, 0, .20)
    stage.solid(at, [tuple(range(6))], HOLLOW, open_now, **MATT)
    bands = face_outward(points, faces, lambda c: np.array([c[0], 0, BELLY - .1]))[::-1]
    stage.solid(at, bands, CORE, open_now, ambient=.55, diffuse=.40, mirror=.40, shine=.35, rim=.1)


def wing_cases(stage):
    open_now = APART > .004
    s = np.array([0, .16, .36, .56, .75, .90, 1.0])
    widths = .67 * (1 - s ** 3.0) ** .55 * (.90 + .10 * np.sin(np.pi * np.minimum(1, s * 1.7)))
    heights = .43 * (1 - s ** 2.4) ** .60 * (.86 + .14 * np.sin(np.pi * np.minimum(1, s * 1.5)))
    rim = [0, 1, 2, 3] + [4 * i + 3 for i in range(1, 7)] + [4 * i for i in range(5, 0, -1)]
    for side in (1, -1):
        points, faces = dome(.12 - 1.62 * s, widths, heights, [0, 31, 62, 98], BELLY)
        points[:, 1] *= side
        faces = face_outward(points, faces, lambda c: np.array([c[0], side * .12, BELLY - .02]))
        hinge = np.array([.10, side * .16, BELLY + .30])
        swing = rotation('z', -side * .50 * APART) @ rotation('y', .36 * APART) @ rotation('x', side * .30 * APART)
        at = rotate(swing, every_pose(points) - hinge) + hinge
        at = turned(shift(at, -.10 * APART, side * .27 * APART, .36 * APART + BOB))
        stage.flat('inner', at[:, rim], slot=open_now, tolerance=1)
        stage.solid(at, faces, SHELL)
