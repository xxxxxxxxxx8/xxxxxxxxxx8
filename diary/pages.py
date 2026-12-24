"""The diary itself: one Markdown page per day and an index of all days."""
from __future__ import annotations

import json
import re
from datetime import date
from pathlib import Path

from .words import line

MOST = 49
CRITICAL = 9.0
CALM = "No critical bug was published on this day. These were the worst:\n\n"
NOTHING = "Not a single new vulnerability was published on this day.\n"


def path(day: str) -> str:
    return f"diary/{day[:4]}/{day}.md"


def page(day: str, lines: list[str]) -> str:
    when = date.fromisoformat(day)
    above = NOTHING if not lines else "" if any(_score(text) >= CRITICAL for text in lines) else CALM
    return f"# {when:%A}, {when.day} {when:%B %Y}\n\n{above}" + "".join(f"{text}\n" for text in lines)


def _score(text: str) -> float:
    rated = re.match(r"- \*\*([\d.]+)\*\*", text)
    return float(rated[1]) if rated else 0.0


class Diary:
    def __init__(self, folder: Path) -> None:
        self.folder = folder
        self.index = folder / "diary/days.json"
        self.days: dict[str, list[float]] = json.loads(self.index.read_text()) if self.index.exists() else {}

    def lines(self, day: str) -> list[str]:
        file = self.folder / path(day)
        return [text for text in file.read_text().splitlines() if text.startswith("- ")] if file.exists() else []

    def knows(self, bug: dict) -> bool:
        return any(f"[{bug['id']}]" in text for text in self.lines(bug["at"][:10]))

    def add(self, bug: dict) -> bool:
        """Write the bug on the page of the day it was published. False when the page is full or has it already."""
        day = bug["at"][:10]
        lines = self.lines(day)
        if len(lines) >= MOST or self.knows(bug):
            return False
        lines.append(line(bug))
        file = self.folder / path(day)
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(page(day, lines))
        self.days[day] = [len(lines), max(map(_score, lines))]
        self.index.write_text(listing(self.days))
        return True


def listing(days: dict[str, list[float]]) -> str:
    return "{\n" + ",\n".join(f'"{day}": {json.dumps(days[day])}' for day in sorted(days)) + "\n}\n"
