# The den

This is the moving picture on [my profile](https://github.com/xxxxxxxxxx8): a room at night, a hunter with white hair, and a red beetle that runs over my contribution calendar. It lasts sixteen seconds and then begins again.

![The room at night. The hunter sits in front of the monitor, the cat on the window sill.](https://xxxxxxxxxx8.github.io/xxxxxxxxxx8/readme/den.png)

GitHub shows an SVG in a README like any other picture, so there is no JavaScript in it, no font from elsewhere and no video. It is one file of about 550 KB with 1,200 shapes and 700 small animations, all written by the Python code in this folder.

## Draw it yourself

You need Python and two packages. The job below uses Python 3.13. Run this in the folder above this one:

```sh
pip install numpy fonttools
python -m den out
```

It writes two files. `out/den.svg` is the film, which you can open in a browser. `out/den.png` is a still picture for places that do not move.

The lit windows and the tiles under the beetle are days on GitHub. Without a token they come from `activity.json`. To see your own, tell it who you are:

```sh
GITHUB_REPOSITORY_OWNER=your-login GITHUB_TOKEN=your-token python -m den out
```

A [job](../.github/workflows/beetle.yml) does the same every morning. It puts the result on [the site](https://xxxxxxxxxx8.github.io/xxxxxxxxxx8/), from where the profile takes its pictures.

## Where things are

| File | What it does |
| --- | --- |
| `clock.py` | The timetable: when the command is typed, when the hunter looks up, when the view dives through the glass |
| `film.py` | Puts the room, the hunter and the monitor on that timetable |
| `room.py`, `cat.py`, `hunter.py`, `face.py`, `cutin.py`, `insects.py` | Everything that is drawn by hand, as lists of points |
| `world.py`, `title.py` | The road of tiles, the beetle and the big letters, which are worked out in three dimensions |
| `moves.py` | Turns what the camera sees into outlines that change over time |
| `scenes.py` | What the monitor shows |
| `activity.py` | The calendar, and how bright each day is |
| `photo.py` | Paints the still picture without a browser |
| `pen.py`, `letters.py`, `palette.py` | Lines, text and colours for all the others |

To change the story, begin with `clock.py`. To change a colour, begin with `palette.py`.

People who have asked their system for less movement see `den.png` on the profile instead of the film.

The letters come from Dela Gothic One and JetBrains Mono, reduced to what the picture needs. Both are under the [SIL Open Font License](fonts/OFL.txt).
