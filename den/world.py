"""The world behind the glass: a road paved with the contribution calendar, and the beetle that runs on it."""
import math

import numpy as np

from beetle.geometry import face_outward, rotate, rotation, screen_area, tube, unit

from .pen import HEIGHT, WIDTH

WEEK = .32                 # seconds in which one week passes under the beetle
STRIDE = 2 * WEEK          # one full cycle of its six legs
AHEAD, BEHIND = 16, 5      # weeks laid in front of the beetle and behind it

NIGHT, HAZE = '#081f3a', '#0f4560'
TILES = '#113646', '#14524f', '#187058', '#22a066', '#4be388', '#c4ffb0'
SHELL = '#4a0f4c', '#8d1748', '#d9254f', '#ff5a5f', '#ffc79a'
CHEST = '#3c0d46', '#7a1546', '#c0224e', '#ff4d5c', '#ffb48c'
EYES = '#120a24', '#1d1034', '#2f1c4e', '#6a4aa0', '#ffffff'
LIMB, LIMB_LIT, LIMB_FAR, LIMB_FAR_LIT = '#4d1147', '#d8304f', '#2f0c3d', '#83194b'
SUN = unit(np.array([.55, .45, .80]))


def rgb(code):
    return np.array([int(code[i:i + 2], 16) for i in (1, 3, 5)], float)


def mix(a, b, part):
    return '#%02x%02x%02x' % tuple(np.rint(rgb(a) * (1 - part) + rgb(b) * part).astype(int))


def dome(xs, widths, heights, angles, base):
    """A shell along the x axis, as rows of four-sided faces."""
    turn, n = np.radians(angles), len(angles)
    points = [(x, w * math.sin(t), base + h * math.cos(t)) for x, w, h in zip(xs, widths, heights) for t in turn]
    faces = [(i * n + j, (i + 1) * n + j, (i + 1) * n + j + 1, i * n + j + 1) for i in range(len(xs) - 1) for j in range(n - 1)]
    return np.array(points), faces


def rims(faces):
    """The outline of a patch of faces: the edges that no neighbour in the patch shares."""
    follow = {}
    edges = {(a, b) for face in faces for a, b in zip(face, face[1:] + face[:1])}
    for a, b in edges:
        if (b, a) not in edges:
            follow.setdefault(a, []).append(b)
    while follow:
        start = here = next(iter(follow))
        rim = []
        while here in follow:
            rim.append(here)
            onward = follow[here].pop()
            if not follow[here]:
                del follow[here]
            here = onward
            if here == start:
                break
        yield rim


class Lens:
    """A camera on a path. Every argument may be one value or one value for each moment."""
    def __init__(self, moments, eye, target, roll=0., zoom=1500., centre=(WIDTH / 2, HEIGHT / 2)):
        def each(value, size):
            return np.broadcast_to(np.asarray(value, float), (moments, size) if size else (moments,))
        self.moments, self.eye, self.zoom, self.centre = moments, each(eye, 3), each(zoom, 0), each(centre, 2)
        self.ahead = unit(each(target, 3) - self.eye)
        right = unit(np.cross(self.ahead, [0, 0, 1.]))
        up, c, s = np.cross(right, self.ahead), np.cos(each(roll, 0))[:, None], np.sin(each(roll, 0))[:, None]
        self.right, self.up = right * c + up * s, up * c - right * s

    def see(self, points):
        """Points of shape (moments, n, 3) as places in the picture, and how much things grow there."""
        q = points - self.eye[:, None]
        far = np.einsum('tni,ti->tn', q, self.ahead)
        grow = self.zoom[:, None] / np.maximum(far, .05)
        return np.stack([self.centre[:, None, 0] + np.einsum('tni,ti->tn', q, self.right) * grow,
                         self.centre[:, None, 1] - np.einsum('tni,ti->tn', q, self.up) * grow], -1), grow, far


def in_frame(at, far, margin=8):
    low, high = at.min(1), at.max(1)
    return (far.min(1) > .3) & (high[:, 0] > -margin) & (low[:, 0] < WIDTH + margin) & (high[:, 1] > -margin) & (low[:, 1] < HEIGHT + margin)


def in_beats(shown, beat=6):
    """Rounds the moments at which something turns away, so that neighbours turn away together."""
    n = len(shown)
    return shown[np.minimum(np.arange(n) // beat * beat + beat // 2, n - 1)] if n > 60 else shown


class Shot:
    """What one camera sees, as flat shapes in drawing order."""
    def __init__(self, lens):
        self.lens, self.shapes = lens, []

    def add(self, at, colour, shown, sizes=None, **look):
        if shown.any():
            self.shapes.append(dict(at=at, sizes=sizes or [at.shape[1]], colour=colour, shown=shown, **look))

    def flat(self, points, colour, sizes=None, when=True, **look):
        points = np.asarray(points, float)
        at, _, far = self.lens.see(np.repeat(points[None], self.lens.moments, 0) if points.ndim == 2 else points)
        self.add(at, colour, in_frame(at, far) & when, sizes, **look)

    def solid(self, points, faces, tones, when=True):
        """Faces that share a tone and face us at the same moments are joined into one patch."""
        at, _, far = self.lens.see(points)
        patches = {}
        for face in map(list, faces):
            corners = points[:, face]
            normal = unit(sum(np.cross(corners[:, k] - corners[:, 0], corners[:, k + 1] - corners[:, 0]) for k in range(1, len(face) - 1))).mean(0)
            light, gloss = normal @ SUN, (2 * (normal @ SUN) * normal - SUN)[2]
            tone = 4 if light > .5 and gloss > .9 else 0 if light < -.15 else 1 if light < .25 else 2 if light < .66 else 3
            shown = in_beats(screen_area(at[:, face]) > 0) & when
            patches.setdefault((tone, shown.tobytes()), (shown, []))[1].append(face)
        for (tone, _), (shown, patch) in patches.items():
            loops = list(rims(patch))
            around = [corner for loop in loops for corner in loop]
            self.add(at[:, around], tones[tone], shown & in_frame(at[:, around], far[:, around]), [len(loop) for loop in loops], seam=True)

    def limb(self, joints, radii, colour, lit, when=True):
        """A bent leg drawn as one tapered outline, with its upper edge in the light."""
        at, grow, far = self.lens.see(joints)
        along = unit(np.diff(at, axis=1))
        along = np.stack([along[:, 0], unit(along[:, 0] + along[:, 1]), unit(along[:, 1] + along[:, 2]), along[:, 2]], 1)
        across = np.stack([along[..., 1], -along[..., 0]], -1) * (np.asarray(radii) * grow)[..., None]
        across *= np.where(across[:, 1:2, 1:] > 0, -1, 1)
        shown = in_frame(at, far) & when
        self.add(np.concatenate([(at + across)[:, :3], at[:, 3:], (at - across)[:, 2::-1]], 1), colour, shown)
        self.add(np.concatenate([(at + across)[:, :3], (at + across * .25)[:, 2:0:-1], at[:, :1]], 1), lit, shown)


def road(shot, weeks, passed):
    """Tiles for the weeks around the beetle. `passed` counts the weeks that have gone by at each moment."""
    first, last = int(np.floor(passed.min())) - BEHIND, int(np.ceil(passed.max())) + AHEAD
    for row in range(last, first - 1, -1):
        level = weeks[row % len(weeks)]
        starts = [0, *(np.flatnonzero(np.diff(level)) + 1).tolist(), 7]
        for value in sorted(set(level)):
            runs = [(a, b - 1) for a, b in zip(starts, starts[1:]) if level[a] == value]
            shot.flat(tiles(row - passed, runs), mix(TILES[value], HAZE, haze(row - passed.mean())), [4] * len(runs))
    joints = np.array([(x, y + dy, 0.) for y in np.arange(-2.5, 3) for x, dy in ((first, -.06), (last + 1, -.06), (last + 1, .06), (first, .06))])
    shot.flat(joints[None] - np.stack([passed, 0 * passed, 0 * passed], -1)[:, None], NIGHT, [4] * 6, seam=False)


def haze(distance):
    return float(np.clip((distance - 2) / (AHEAD - 2), 0, 1)) ** .8


def tiles(near, runs):
    """Corners of the tiles in one week, for runs of days that lie side by side."""
    x = near[:, None] + np.tile([-.44, .44, .44, -.44], len(runs))
    y = np.array([side for a, b in runs for side in (2.56 - b, 2.56 - b, 3.44 - a, 3.44 - a)])
    return np.stack([x, np.broadcast_to(y, x.shape), np.zeros_like(x)], -1)


def legs(phase):
    """The joints of all six legs, for a phase that grows by one with each stride."""
    stride, ground, thigh, shin, n = 2., .58, .66, .82, len(phase)
    for side in (1, -1):
        for hip_x, foot_x, foot_y, trio in ((.50, 1.24, 1.06, 0), (.02, -.14, 1.40, 1), (-.42, -1.16, 1.18, 0)):
            p = (phase + .5 * ((trio + (side < 0)) % 2)) % 1
            swing = np.clip((p - ground) / (1 - ground), 0, 1)
            reach = stride * ground * .55 * np.where(p < ground, .5 - p / ground, swing ** 2 * (3 - 2 * swing) - .5)
            raised = .26 * np.where(p < ground, 0, np.sin(np.pi * swing))
            hip = np.stack([np.full(n, hip_x), np.full(n, side * .58), np.full(n, .27)], -1)
            foot = np.stack([foot_x + reach, np.full(n, side * foot_y), .05 + raised], -1)
            line = foot - hip
            length = np.minimum(np.linalg.norm(line, axis=-1), (thigh + shin) * .99)
            bend = (thigh ** 2 + length ** 2 - shin ** 2) / (2 * thigh * length)
            along = unit(line)
            lift = unit(np.array([0, 0, 1.]) - along * along[:, 2:3])
            knee = hip + thigh * (along * bend[:, None] + lift * np.sqrt(np.maximum(0, 1 - bend ** 2))[:, None])
            toe = foot + .36 * unit(line * [1, 1, 0])
            toe[:, 2] -= .03 + .07 * (raised > .02)
            yield side, np.stack([hip, knee, foot, toe], 1)


def draw_legs(shot, phase, sides=(1, -1)):
    for side, joints in legs(phase):
        if side in sides:
            shot.limb(joints, (.06, .10, .05, 0), *((LIMB_FAR, LIMB_FAR_LIT) if side > 0 else (LIMB, LIMB_LIT)))


def draw_shadow(shot):
    ring = np.linspace(0, 2 * np.pi, 33)[:-1]
    shot.flat(np.stack([-.15 + 1.75 * np.cos(ring), 1.02 * np.sin(ring), 0 * ring + .01], -1), '#04101f', opacity=.5)


def draw_body(shot, phase=None):
    """Jaws, head, chest and wing cases, far parts first. With a phase, the body sways as it runs."""
    n, belly = shot.lens.moments, .34
    phase = np.zeros(n) if phase is None else phase
    lean = rotation('x', .035 * np.sin(2 * np.pi * phase)) @ rotation('y', .02 * np.sin(4 * np.pi * phase))
    lift = np.stack([0 * phase, 0 * phase, .035 * np.sin(4 * np.pi * phase)], -1)[:, None]

    def moved(points):
        return rotate(lean, np.repeat(np.asarray(points, float)[None], n, 0)) + lift

    def horn(spine, radii, sides, when):
        points, faces = tube(spine, radii, sides, np.pi / sides)
        shot.solid(moved(points), face_outward(points, faces, lambda c: spine[np.argmin(((spine - c) ** 2).sum(1))]), CHEST, when)

    def jaws(when):
        for side in (1, -1):
            up = np.array([0, 0, belly])
            horn(np.array([(1.02, .17, .05), (1.30, .40, .06), (1.68, .50, .12), (2.02, .36, .20), (2.16, .06, .28)]) * [1, side, 1] + up,
                 (.125, .125, .10, .07, .012), 4, when)
            horn(np.array([(1.60, .46, .10), (1.62, .30, .13), (1.66, .20, .16)]) * [1, side, 1] + up, (.07, .045, .008), 3, when)
            feeler = np.array([(1.0, .34, .12), (1.22, .70, .34), (1.58, .92, .30), (1.74, .94, .20)]) * [1, side, 1] + up
            shot.flat(moved(feeler), '#ff8f6b', line=7, when=when)

    def head(when):
        points, faces = dome([.74, .92, 1.08, 1.18], [.38, .46, .42, .24], [.26, .27, .20, .08], [-98, -60, -22, 22, 60, 98], belly)
        shot.solid(moved(points), face_outward(points, faces, lambda c: np.array([min(c[0], 1.), 0, belly - .1])), CHEST, when)
        for side in (1, -1):
            points, faces = dome([.90, .98, 1.06], [.02, .09, .02], [.02, .10, .02], [-90, -30, 30, 90], belly + .08)
            middle = np.array([.98, side * .43, belly])
            points = points + [0, side * .43, 0]
            shot.solid(moved(points), face_outward(points, faces, lambda c: middle), EYES, when)

    def chest(when):
        points, faces = dome([.14, .24, .44, .62, .78], [.60, .67, .69, .60, .42], [.40, .46, .46, .38, .26], [-100, -66, -36, -11, 11, 36, 66, 100], belly)
        shot.solid(moved(points), face_outward(points, faces, lambda c: np.array([c[0], 0, belly - .05])), CHEST, when)

    def wings(when):
        s = np.array([0, .10, .25, .42, .59, .75, .89, 1.])
        wide = .70 * (1 - s ** 3.2) ** .52 * (.92 + .09 * np.sin(np.pi * np.minimum(1, s * 1.6)))
        high = .50 * (1 - s ** 2.6) ** .58 * (.88 + .13 * np.sin(np.pi * np.minimum(1, s * 1.5)))
        for side in (1, -1):
            points, faces = dome(.14 - 1.62 * s, wide, high, [1.5, 18, 37, 57, 79, 101], belly)
            points[:, 1] *= side
            shot.solid(moved(points), face_outward(points, faces, lambda c: np.array([c[0], side * .1, belly - .02])), SHELL, when)
        shot.flat(moved(np.stack([.12 - 1.58 * s, 0 * s, belly + high + .004], -1)), SHELL[0], line=5, when=when)
        arch = np.radians(np.linspace(-100, 100, 11))
        opening = np.stack([0 * arch + .13, .98 * wide[0] * np.sin(arch), belly + .98 * high[0] * np.cos(arch)], -1)
        shot.flat(moved(opening), CHEST[0], when=when & (shot.lens.eye[:, 0] > .2))

    parts, from_behind = [jaws, head, chest, wings], shot.lens.eye[:, 0] < .3
    for order, when in ((parts, from_behind), (parts[::-1], ~from_behind)):
        if when.any():
            for part in order:
                part(when)
