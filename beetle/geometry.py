import math

import numpy as np

from .motion import HEADING, POSES

WIDTH, HEIGHT = 2400, 1480

ELEVATION, DISTANCE, SCALE = math.radians(33), 13.0, 318.0
FORWARD = np.array([0, math.cos(ELEVATION), -math.sin(ELEVATION)])
UPWARD = np.array([0, math.sin(ELEVATION), math.cos(ELEVATION)])
EYE = np.array([0, 0, .35]) - DISTANCE * FORWARD


def project(points):
    q = points - EYE
    zoom = SCALE * DISTANCE / (q @ FORWARD)
    return np.stack([WIDTH / 2 + q[..., 0] * zoom, 580 - (q @ UPWARD) * zoom], -1)


def unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


def rotation(axis, angle):
    a = np.asarray(angle, float)
    c, s, o, i = np.cos(a), np.sin(a), np.zeros_like(a), np.ones_like(a)
    rows = {'x': [[i, o, o], [o, c, -s], [o, s, c]],
            'y': [[c, o, s], [o, i, o], [-s, o, c]],
            'z': [[c, -s, o], [s, c, o], [o, o, i]]}[axis]
    return np.moveaxis(np.array(rows), (0, 1), (-2, -1))


def rotate(matrix, points):
    return np.einsum('nij,nkj->nki', matrix, points)


def every_pose(points):
    return np.repeat(np.asarray(points, float)[None], POSES, 0)


def shift(points, x=0., y=0., z=0.):
    x, y, z, _ = np.broadcast_arrays(x, y, z, np.zeros(POSES))
    return points + np.stack([x, y, z], -1)[:, None]


_turntable = rotation('z', HEADING)


def turned(points):
    return rotate(_turntable, points)


def screen_area(outline):
    following = np.roll(outline, -1, -2)
    return -.5 * (outline[..., 0] * following[..., 1] - following[..., 0] * outline[..., 1]).sum(-1)


def dome(xs, widths, heights, angles, base, flip=0):
    a, n = np.radians(angles), len(angles)
    points = [(x, w * math.sin(t), base + h * math.cos(t))
              for x, w, h in zip(xs, widths, heights) for t in a]
    faces = []
    for i in range(len(xs) - 1):
        for j in range(n - 1):
            p, q, r, s = i * n + j, (i + 1) * n + j, (i + 1) * n + j + 1, i * n + j + 1
            faces += [(p, q, r), (p, r, s)] if (i + j + flip) % 2 else [(p, q, s), (q, r, s)]
    return np.array(points), faces


def tube(joints, radii, sides, phase):
    p = np.asarray(joints, float)
    along = unit(np.gradient(p, axis=-2))
    side = unit(np.cross(along, [0, 0, 1.0]))
    over = np.cross(side, along)
    ring = phase + 2 * np.pi * np.arange(sides) / sides
    points = p[..., None, :] + np.asarray(radii)[:, None, None] * (
        np.cos(ring)[:, None] * side[..., None, :] + np.sin(ring)[:, None] * over[..., None, :])
    count = p.shape[-2]
    faces = [(i * sides + k, i * sides + (k + 1) % sides, (i + 1) * sides + (k + 1) % sides, (i + 1) * sides + k)
             for i in range(count - 1) for k in range(sides)]
    return points.reshape(*p.shape[:-2], count * sides, 3), faces


def face_outward(points, faces, inside):
    kept = []
    for face in faces:
        p = points[list(face)]
        normal = sum(np.cross(p[k] - p[0], p[k + 1] - p[0]) for k in range(1, len(face) - 1))
        if np.linalg.norm(normal) > 1e-6:
            centre = p.mean(0)
            kept.append(face if normal @ (centre - inside(centre)) > 0 else face[::-1])
    return kept
