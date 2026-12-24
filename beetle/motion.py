import numpy as np

LOOP = 16.0
TICKS = 1000
SAMPLE = np.arange(0, TICKS + 1, 5)
TIME = SAMPLE / TICKS * LOOP
POSES = len(TIME)

HALT, RESUME = (3.4, 4.3), (10.5, 11.4)
OPEN, CLOSE = (4.5, 6.1), (9.1, 10.4)

PITCH = .47
WEEKS, DAYS = 10, 7
CYCLES = 6


def ease(start, end, t):
    x = np.clip((np.asarray(t, float) - start) / (end - start), 0, 1)
    return x * x * x * (x * (6 * x - 15) + 10)


_fine = np.linspace(0, LOOP, 8001)
_speed = 1 - ease(*HALT, _fine) + ease(*RESUME, _fine)
_distance = np.concatenate([[0], np.cumsum((_speed[1:] + _speed[:-1]) / 2)])


def walked(t):
    return np.interp(t, _fine, _distance / _distance[-1])


_turn = 2 * np.pi * (TIME - 6.9) / LOOP
_overshoot = .07 * np.sin(np.pi * np.clip((TIME - 5.3) / 1.5, 0, 1))

HEADING = np.radians(-56) + _turn - .52 * np.sin(_turn)
APART = (ease(*OPEN, TIME) + _overshoot) * (1 - ease(*CLOSE, TIME))
WALKING = np.interp(TIME, _fine, _speed)
GAIT = walked(TIME) * CYCLES
TRAVEL = (walked(TIME) * WEEKS + (-walked(7.0) * WEEKS) % 1) * PITCH
BOB = .018 * np.sin(4 * np.pi * GAIT) * WALKING
