"""One clock for picture, captions and sound (seconds)."""
import numpy as np
FPS = 30
SHOTS = dict(A=(0, 2.5), B=(2.5, 5), C=(5, 9), D=(9, 13.5), E=(13.5, 16.2), F=(16.2, 20.0))      # F = the banner shot
END = SHOTS["F"][1]
STAMP = lambda row, col: .42 + .10 * row + .11 * abs(col) if (row or col) else .12               # when each number lands
WALK, STOP, POINT, FLIP, WAVE = 5.15, 6.65, 6.95, 7.25, 7.55                                      # Maro enters, stops, points; card flips; colour spreads
CARDS = (9.15, 10.2, 11.4)
CERT, CLAP = 14.35, 14.55                                                                         # certificate lands
BANNER0 = 1.15                                                                                    # banner footage time at the start of F


def ease(t, a, b):
    x = np.clip((t - a) / (b - a), 0, 1); return float(x * x * x * (x * (6 * x - 15) + 10))


def out(t, a, b, p=3):
    return float(1 - (1 - np.clip((t - a) / (b - a), 0, 1)) ** p)


def pop(t, a, d=.45, k=1.9):
    """0 -> 1 with an overshoot."""
    x = float(np.clip((t - a) / d, 0, 1)) - 1; return 0. if t <= a else x * x * ((k + 1) * x + k) + 1
