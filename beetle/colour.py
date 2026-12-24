import numpy as np

from .geometry import EYE, unit

LMS = np.array([[.4122214708, .5363325363, .0514459929],
                [.2119034982, .6806995451, .1073969566],
                [.0883024619, .2817188376, .6299787005]])
OKLAB = np.array([[.2104542553, .7936177850, -.0040720468],
                  [1.9779984951, -2.4285922050, .4505937099],
                  [.0259040371, .7827717662, -.8086757660]])

# Keyed by viewing angle, from 0 (edge-on) to 1 (facing the camera), like a real beetle's shell.
SHELL = {0: 'a02a7a', .20: '5b35c9', .40: '1b5fc4', .60: '0a8a90', .80: '0fa35f', 1: '86d64a'}
CHEST = {0: '3b2390', .22: '6a2bb0', .42: 'a62a74', .62: 'cf4a2f', .82: 'e07f27', 1: 'eeb244'}
JAW = {0: '6a289f', .30: 'b83560', .60: 'df7029', 1: 'f2b84c'}
LEG = {0: '2a1f66', .40: '154c70', .70: '0f5a58', 1: '1f6248'}
CORE = {0: '7d1426', .45: 'd8401f', .80: 'ff8f2e', 1: 'ffd873'}
EYES = {0: '120a24', 1: '2b1a4d'}
HOLLOW = {0: '120d26', 1: '1d1a3a'}
MATT = dict(ambient=.9, diffuse=.1, shine=0, rim=0)

KEY_LIGHT = unit(np.array([-.50, -.50, .80]))
RIM_LIGHT = unit(np.array([.75, .45, .45]))


def blend(stops, x):
    rgb = np.array([[int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)] for h in stops.values()])
    linear = np.where(rgb <= .04045, rgb / 12.92, ((rgb + .055) / 1.055) ** 2.4)
    lab = np.cbrt(linear @ LMS.T) @ OKLAB.T
    mixed = np.stack([np.interp(x, list(stops), lab[:, i]) for i in range(3)], -1)
    return (mixed @ np.linalg.inv(OKLAB).T) ** 3 @ np.linalg.inv(LMS).T


def shade(stops, normal, centre, ambient=.30, diffuse=.42, mirror=.62, shine=.55, gloss=48, rim=.35):
    view = unit(EYE - centre)
    facing = np.clip((normal * view).sum(-1), 0, 1)
    bounce = 2 * facing[..., None] * normal - view
    sky = np.interp(bounce[..., 2], [-1, -.15, .05, .35, .75, 1], [.55, .30, .06, .55, 1.15, 1.0])
    lamp = np.exp(-((bounce @ KEY_LIGHT - 1) / .16) ** 2)
    light = ambient + diffuse * np.clip(normal @ KEY_LIGHT, 0, 1) + mirror * (sky + .55 * lamp)
    glint = np.clip((normal * unit(view + KEY_LIGHT)).sum(-1), 0, 1) ** gloss
    edge = (1 - facing) ** 2 * np.clip(normal @ RIM_LIGHT, 0, 1)
    colour = np.clip(blend(stops, facing) * light[..., None]
                     + shine * glint[..., None] * np.array([1, .97, .88])
                     + rim * edge[..., None] * np.array([.55, .45, 1]), 0, 1)
    return np.where(colour <= .0031308, colour * 12.92, 1.055 * colour ** (1 / 2.4) - .055)
