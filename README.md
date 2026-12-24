# The bug diary

One page for every day since 1 January 2023, one commit for every bug.

A page has the vulnerabilities that were published on that day and that the National Vulnerability Database rates as critical, each with its score, the product and the weakness behind it. When a day had more than 49, the 49 worst are in. When it had none, the page has the worst ones by the rating of their finders, at most ten. On three days in four years nothing was published at all, and the page says so.

| File | What is in it |
| --- | --- |
| [`diary/2024/2024-03-29.md`](diary/2024/2024-03-29.md) | one day, here the one on which the back door in xz came out |
| [`diary/days.json`](diary/days.json) | the number of bugs and the highest score of every day |

## Who writes it

The pages up to 24 December 2026 were written by a script in one evening, and each of those commits carries the time at which its bug was published. Since then a job runs several times a day, looks for new entries and notes them when it finds them. It lives in [`diary/`](https://github.com/xxxxxxxxxx8/xxxxxxxxxx8/tree/main/diary) on the main branch.

This product uses the NVD API but is not endorsed or certified by the NVD. CVE numbers and descriptions come from the [CVE Program](https://www.cve.org/). For twelve days on which the database stood still, the dates of the CVE records count.

The other files on this branch are the website of the profile.
