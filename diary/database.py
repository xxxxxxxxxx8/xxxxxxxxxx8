"""Reads the National Vulnerability Database, slowly enough to stay a welcome guest."""
from __future__ import annotations

import json
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import date

ADDRESS = "https://services.nvd.nist.gov/rest/json/cves/2.0"
PAUSES = (0, 10, 20, 40, 60, 90, 120)
BETWEEN = 7


class Database:
    def __init__(self) -> None:
        self._last = 0.0

    def _ask(self, **question: object) -> dict:
        address = f"{ADDRESS}?{urllib.parse.urlencode(question)}&noRejected"
        problem: Exception | None = None
        for pause in PAUSES:
            time.sleep(max(pause, BETWEEN - (time.monotonic() - self._last), 0) if self._last else 0)
            self._last = time.monotonic()
            try:
                request = urllib.request.Request(address, headers={"User-Agent": "bug-diary"})
                with urllib.request.urlopen(request, timeout=90) as answer:
                    return json.load(answer)
            except (urllib.error.URLError, TimeoutError, ConnectionError, ValueError) as error:
                problem = error
        raise SystemExit(f"The database does not answer: {problem}")

    def published(self, first: date, last: date, **filters: str) -> dict[str, dict]:
        found: dict[str, dict] = {}
        start = 0
        while True:
            page = self._ask(pubStartDate=f"{first}T00:00:00.000", pubEndDate=f"{last}T23:59:59.999", resultsPerPage=2000, startIndex=start, **filters)
            found |= {item["cve"]["id"]: _bug(item["cve"]) for item in page["vulnerabilities"]}
            start += page["resultsPerPage"]
            if not page["resultsPerPage"] or start >= page["totalResults"]:
                return found

    def rated(self, first: date, last: date, level: str) -> dict[str, dict]:
        """What the database itself puts on this level. The rating of the finder may be another one."""
        found = self.published(first, last, cvssV3Severity=level) | self.published(first, last, cvssV4Severity=level)
        return {number: bug | {"score": bug["own"] or bug["score"]} for number, bug in found.items()}


def _bug(entry: dict) -> dict:
    ratings = [rating for version, group in entry.get("metrics", {}).items() if version.startswith(("cvssMetricV3", "cvssMetricV4")) for rating in group]
    products = (match["criteria"].split(":")[3:5] for setup in entry.get("configurations", []) for node in setup["nodes"] for match in node["cpeMatch"] if match.get("vulnerable"))
    return {
        "id": entry["id"],
        "at": entry["published"],
        "score": max((rating["cvssData"]["baseScore"] for rating in ratings), default=0),
        "own": max((rating["cvssData"]["baseScore"] for rating in ratings if rating["type"] == "Primary"), default=0),
        "cwe": sorted({item["value"] for weakness in entry.get("weaknesses", []) for item in weakness["description"] if item["value"].startswith("CWE-")}),
        "text": next((" ".join(item["value"].split()) for item in entry["descriptions"] if item["lang"] == "en"), ""),
        "cpe": next(products, None),
        "exploited": entry.get("cisaExploitAdd"),
        "title": entry.get("cisaVulnerabilityName"),
    }
