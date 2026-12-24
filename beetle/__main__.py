import json
import sys
from pathlib import Path

import numpy as np

from .board import draw_board
from .insect import draw_insect
from .lettering import draw_name
from .stage import Stage
from .svg import THEMES, write_svg

NAME = 'BUG HUNTER'


def main(folder='out'):
    activity = json.loads(Path(__file__).with_name('activity.json').read_text())
    stage = Stage()
    draw_board(stage, np.array(activity['weeks']))
    draw_insect(stage)
    draw_name(stage, NAME)

    out = Path(folder)
    out.mkdir(exist_ok=True)
    for theme in THEMES:
        file = out / f'beetle-{theme}.svg'
        write_svg(stage, file, theme, NAME)
        print(f'{file}: {file.stat().st_size // 1024} KB')


main(*sys.argv[1:])
