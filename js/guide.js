// The field guide: a drawer with six cases, and one card for each bug.
import { copy, make, setting } from './make.js';

export const caught = () => JSON.parse(setting('caught') ?? '{}');

export function remember(bug) {
  const all = caught();
  all[bug] ??= new Date().toISOString().slice(0, 10);
  setting('caught', JSON.stringify(all));
}

const day = date => new Intl.DateTimeFormat('en-GB', { dateStyle: 'long' }).format(new Date(`${date}T12:00`));

export default function guide(body) {
  const bugs = [...document.querySelectorAll('#guide .bug')].map(({ id }) => id);
  const name = id => document.querySelector(`#${id} h3`).textContent;

  function drawer() {
    const cases = copy('#guide .drawer');
    const found = caught();
    for (const [index, link] of [...cases.querySelectorAll('a')].entries()) {
      link.href = `#/guide/${bugs[index]}`;
      if (found[bugs[index]]) link.prepend(make('span', { class: 'caught' }, 'Caught'));
    }
    const count = Object.keys(found).length;
    const news = count ? `You have caught ${count === 6 ? 'all six of them' : `${count} of the six`} on this desktop.` : 'They also crawl over this desktop now and then. Click one to catch it.';
    body.replaceChildren(make('p', { class: 'intro' }, 'Six bugs that live in web applications, each next to the animal that behaves like it. ', news), cases);
  }

  function card(id) {
    const next = bugs[(bugs.indexOf(id) + 1) % bugs.length];
    const twin = copy(`#${id}`);
    const date = caught()[id];
    if (date) twin.querySelector('.fix').append(make('p', { class: 'made' }, `You caught this one on ${day(date)}, on this desktop.`));
    body.replaceChildren(make('div', { class: 'card' }, make('nav', { 'aria-label': 'Field guide' }, make('a', { href: '#/guide' }, 'All six bugs'), make('a', { href: `#/guide/${next}` }, `Next: ${name(next)}`)), twin));
    body.scrollTop = 0;
  }

  return { show: id => (bugs.includes(id) ? card(id) : drawer()) };
}
