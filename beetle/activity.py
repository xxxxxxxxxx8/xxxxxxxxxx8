import json
import os
import urllib.request
from pathlib import Path

WEEKS = 10
LEVELS = ['NONE', 'FIRST_QUARTILE', 'SECOND_QUARTILE', 'THIRD_QUARTILE', 'FOURTH_QUARTILE']
QUERY = '''
query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      contributionCalendar {
        weeks { contributionDays { weekday contributionLevel } }
      }
    }
  }
}
'''


def read_calendar(login):
    request = urllib.request.Request(
        os.environ.get('GITHUB_GRAPHQL_URL', 'https://api.github.com/graphql'),
        data=json.dumps({'query': QUERY, 'variables': {'login': login}}).encode(),
        headers={'Authorization': f'Bearer {os.environ["GITHUB_TOKEN"]}', 'User-Agent': 'beetle'},
    )
    with urllib.request.urlopen(request, timeout=30) as reply:
        answer = json.load(reply)
    if answer.get('errors'):
        raise SystemExit(f'GitHub refused the query: {answer["errors"][0].get("message")}')
    return answer['data']['user']['contributionsCollection']['contributionCalendar']['weeks']


def last_weeks(calendar):
    board = [[0] * 7 for _ in range(WEEKS)]
    for row, week in zip(board, calendar[-WEEKS:]):
        for day in week['contributionDays']:
            row[day['weekday']] = LEVELS.index(day['contributionLevel'])
    return board


def main():
    login = os.environ['GITHUB_REPOSITORY_OWNER']
    calendar = read_calendar(login)
    if all(day['contributionLevel'] == 'NONE' for week in calendar for day in week['contributionDays']):
        print('No public activity, so the board stays as it is. Is the profile private?')
        return
    board = {'login': login, 'weeks': last_weeks(calendar)}
    Path(__file__).with_name('activity.json').write_text(json.dumps(board) + '\n')
    print('Board updated.')


if __name__ == '__main__':
    main()
