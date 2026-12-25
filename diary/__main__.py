"""python -m diary FOLDER: note the new critical bugs in the checkout of the website, one commit for each."""
from __future__ import annotations

import subprocess
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path

from .database import Database
from .pages import CRITICAL, Diary
from .words import message

LOOK_BACK = timedelta(days=60)
ON_A_CALM_DAY = 3
AT_MOST = 10
EVENING = 20


def commit(folder: Path, text: str) -> None:
    subprocess.run(["git", "-C", str(folder), "add", "diary"], check=True)
    subprocess.run(["git", "-C", str(folder), "commit", "--quiet", "--message", text], check=True)


def worst(published: list[dict]) -> list[dict]:
    """The critical ones by the rating of their finders, or simply the three worst."""
    ordered = sorted(published, key=lambda bug: (-bug["score"], bug["at"]))
    critical = [bug for bug in ordered if bug["score"] >= CRITICAL]
    return critical[:AT_MOST] if len(critical) > ON_A_CALM_DAY else ordered[:ON_A_CALM_DAY]


def main(folder: Path) -> None:
    now = datetime.now(UTC)
    today = now.date().isoformat()
    database, diary = Database(), Diary(folder)
    bugs = list(database.rated(now.date() - LOOK_BACK, now.date(), "CRITICAL").values())
    looked_at = len(bugs)
    if now.hour >= EVENING and not diary.lines(today) and not any(bug["at"].startswith(today) for bug in bugs):
        bugs += worst(list(database.published(now.date(), now.date()).values()))
    noted = 0
    for bug in sorted(bugs, key=lambda bug: (bug["at"], bug["id"])):
        if diary.add(bug):
            commit(folder, message(bug))
            noted += 1
    print(f"{looked_at} critical bugs of the last {LOOK_BACK.days} days looked at, {noted} noted")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
