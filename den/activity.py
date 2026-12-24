"""The contribution calendar of the profile: 53 weeks of seven days, Sunday first."""
import json
import os
import urllib.request
from pathlib import Path

import numpy as np

WEEKS, BRIGHTEST = 53, 5
SAVED = Path(__file__).with_name('activity.json')
QUERY = '''
query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      contributionCalendar {
        weeks { contributionDays { weekday contributionCount } }
      }
    }
  }
}
'''


def fetch(login, token):
    request = urllib.request.Request(
        os.environ.get('GITHUB_GRAPHQL_URL', 'https://api.github.com/graphql'),
        data=json.dumps({'query': QUERY, 'variables': {'login': login}}).encode(),
        headers={'Authorization': f'Bearer {token}', 'User-Agent': 'den'},
    )
    with urllib.request.urlopen(request, timeout=30) as reply:
        answer = json.load(reply)
    if answer.get('errors'):
        raise ValueError(answer['errors'][0].get('message'))
    calendar = answer['data']['user']['contributionsCollection']['contributionCalendar']['weeks']
    weeks = [[0] * 7 for _ in range(WEEKS)]
    for row, week in zip(reversed(weeks), reversed(calendar)):
        for day in week['contributionDays']:
            row[day['weekday']] = day['contributionCount']
    if not any(map(any, weeks)):
        raise ValueError('it shows no public activity')
    return weeks


def latest():
    """Fresh numbers when there is a token and GitHub answers, the saved ones otherwise."""
    saved = json.loads(SAVED.read_text())
    token, login = os.environ.get('GITHUB_TOKEN'), os.environ.get('GITHUB_REPOSITORY_OWNER', saved['login'])
    if not token:
        print('GITHUB_TOKEN is not set, so the picture uses the saved calendar.')
        return saved
    try:
        return {'login': login, 'weeks': fetch(login, token)}
    except (OSError, ValueError, KeyError, TypeError) as reason:
        print(f'The calendar could not be read ({reason}), so the picture uses the saved one.')
        return saved


def brightness(weeks):
    """Steps from 0 to 5. The busiest ordinary day sets the scale: a single day with hundreds would leave all others dark."""
    counts = np.array(weeks)
    top = np.percentile(counts[counts > 0], 97)
    return np.minimum(BRIGHTEST, np.ceil(BRIGHTEST * counts / top)).astype(int)


def save(calendar):
    rows = ',\n    '.join(json.dumps(week) for week in calendar['weeks'])
    SAVED.write_text(f'{{\n  "login": {json.dumps(calendar["login"])},\n  "weeks": [\n    {rows}\n  ]\n}}\n')


if __name__ == '__main__':
    save(latest())
