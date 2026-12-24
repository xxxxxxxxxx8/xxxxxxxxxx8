import sys
from pathlib import Path

from .activity import brightness, latest
from .film import moving_picture, still_picture
from .photo import photograph

BOARD = 25  # Twenty-five weeks run past in eight seconds, so the board repeats twice in one loop.


def main(folder='out'):
    out = Path(folder)
    out.mkdir(parents=True, exist_ok=True)
    weeks = brightness(latest()['weeks'])
    days, board = weeks.ravel().tolist(), weeks[-BOARD:]
    (out / 'den.svg').write_text(moving_picture(days, board))
    (out / 'den.png').write_bytes(photograph(still_picture(days, board)))
    for file in (out / 'den.svg', out / 'den.png'):
        print(f'{file}: {file.stat().st_size // 1024} KB')


main(*sys.argv[1:])
