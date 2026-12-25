// The bug diary: a street at night in which every house is a month and every window is a day.
import { calm, make, style } from './make.js';

const FOLDER = new URL('../diary/', import.meta.url).href;
const NVD = 'https://nvd.nist.gov/vuln/detail/';
const LINE = /^- \*\*([\d.]+|unrated)\*\* \[(CVE-\d{4}-\d{4,})\]\([^)\s]*\): (.*?)( \*Used in attacks\.\*)?$/;
const STEPS = [1, 5, 10, 18, 30];
const FEW = 12;
const words = (date, options) => new Intl.DateTimeFormat('en-GB', { timeZone: 'UTC', ...options }).format(new Date(`${date}T00:00Z`));
const long = date => words(date, { dateStyle: 'full' }).replace(',', '');
const bugs = count => (count === 1 ? '1 bug' : `${amount(count)} bugs`);
let index;

async function read(path) {
  const reply = await fetch(FOLDER + path);
  if (!reply.ok) throw new Error(`${path}: ${reply.status}`);
  return reply;
}

function days() {
  index ??= read('days.json').then(reply => reply.json()).then(all => new Map(Object.entries(all).filter(([date]) => /^\d{4}-\d\d-\d\d$/.test(date)).sort(([a], [b]) => (a < b ? -1 : 1))));
  index.catch(() => { index = null; });
  return index;
}

// The files hold text by strangers. It is taken apart here and only ever shown as text.
export async function page(date) {
  const text = await (await read(`${date.slice(0, 4)}/${date}.md`)).text();
  const found = { date, note: '', bugs: [] };
  for (const line of text.split('\n')) {
    const [, score, id, rest, used] = line.match(LINE) ?? [];
    if (id) found.bugs.push({ id, score, text: rest.replace(/\\(.)/g, '$1'), used: Boolean(used) });
    else if (line.trim() && !line.startsWith('#') && !line.startsWith('- ')) found.note = line.trim();
  }
  found.bugs.sort((a, b) => b.used - a.used || (Number(b.score) || 0) - (Number(a.score) || 0));
  return found;
}
export const newest = async () => [...(await days()).keys()].at(-1);
export const known = async () => days();

export function summary([count, worst]) {
  if (!count) return 'nothing new was published';
  return worst >= 9 ? `${amount(count)} critical ${count === 1 ? 'bug' : 'bugs'}, the worst scored ${worst.toFixed(1)}` : 'no critical bug';
}

// A page holds 49 bugs at most. A day that fills it may have had more.
const FULL = 49;
const amount = count => (count >= FULL ? `at least ${count}` : String(count));

function entry({ id, score, text, used }) {
  const end = text.search(/[.!?] (?=[A-Z0-9"'(/])/);
  const [head, tail] = end > 0 && end < 110 ? [text.slice(0, end + 1), text.slice(end + 1)] : ['', text];
  const title = /^[a-z -]+\.$/.test(head) ? head[0].toUpperCase() + head.slice(1) : head;
  return make('li', { class: used ? 'used' : null }, make('b', { class: 'score', title: 'Severity from 0 to 10 (CVSS)' }, score), make('div', {},
    make('a', { href: NVD + id, target: '_blank', rel: 'noopener noreferrer' }, id), used && make('em', {}, 'Used in attacks'), make('p', {}, title && make('strong', {}, title), tail)));
}

export async function diary(host, { here } = {}) {
  await style('diary');
  host.replaceChildren(make('p', { class: 'made', role: 'status' }, 'The diary is loading.'));
  let all;
  try {
    all = await days();
  } catch {
    host.replaceChildren(make('div', { class: 'trouble' }, make('p', {}, 'The diary did not load. Check your connection, then try again.'), make('button', { type: 'button', class: 'button', onclick: () => diary(host, { here }) }, 'Try again')));
    return { show() {} };
  }
  const dates = [...all.keys()];
  const last = dates.at(-1);
  const cells = new Map();
  let chosen;

  const caption = make('p', { class: 'caption' });
  const street = make('div', { class: 'street', role: 'group', 'aria-label': 'Calendar. Arrow keys move by day and week, Page Up and Page Down by month.' }, houses());
  const years = [...new Set(dates.map(date => date.slice(0, 4)))].reverse();
  const city = make('div', { class: 'city' }, make('div', { class: 'sky' }, street), caption);
  const day = make('article', { class: 'day', tabindex: -1 });
  const latest = make('ol', {});
  const more = make('button', { type: 'button', class: 'plain', onclick: () => list(latest.childElementCount + FEW) }, 'Show earlier days');
  const wish = birthday();
  host.replaceChildren(make('div', { class: 'diary' },
    make('div', { class: 'tools' }, wish, make('p', { class: 'years' }, 'Walk to ', years.map(year => make('button', { type: 'button', class: 'plain', onclick: () => walk(cells.has(`${year}-01-01`) ? dates.findLast(date => date.startsWith(year)) : last, true) }, year)))),
    city, make('div', { class: 'pages' }, day, make('aside', {}, make('h4', {}, 'Latest days'), latest, more))));
  list(FEW);

  function houses() {
    const months = new Map();
    for (const date of dates) months.set(date.slice(0, 7), [...months.get(date.slice(0, 7)) ?? [], date]);
    return [...months].map(([month, own]) => {
      const start = (new Date(`${month}-01T00:00Z`).getUTCDay() + 6) % 7;
      return make('section', { class: 'house', 'data-roof': Number(month.slice(5)), 'aria-label': words(`${month}-01`, { month: 'long', year: 'numeric' }) },
        make('div', { class: 'floors' }, own.map(date => {
          const [count, worst] = all.get(date);
          const place = start + Number(date.slice(8));
          const cell = make('button', { type: 'button', tabindex: -1, 'data-date': date, 'data-lit': worst >= 9 ? STEPS.findLastIndex(step => count >= step) + 1 : 0, 'aria-label': `${long(date)}, ${summary([count, worst])}` });
          cell.style.gridArea = `${Math.ceil(place / 7)} / ${(place - 1) % 7 + 1}`;
          cells.set(date, cell);
          return cell;
        })),
        make('p', { 'aria-hidden': 'true' }, words(`${month}-01`, { month: 'long', year: 'numeric' })));
    });
  }

  function months(date, step) {
    const [year, month, number] = date.split('-').map(Number);
    const ends = new Date(Date.UTC(year, month + step, 0)).getUTCDate();
    return dates.indexOf(new Date(Date.UTC(year, month - 1 + step, Math.min(number, ends))).toISOString().slice(0, 10));
  }

  function walk(date, only) {
    const house = cells.get(date).closest('.house');
    const left = house.offsetLeft - (street.clientWidth - house.offsetWidth) / 2;
    street.scrollTo({ left, behavior: calm() || !only ? 'instant' : 'smooth' });
  }

  function say(date) {
    caption.textContent = `${long(date)}: ${summary(all.get(date))}.`;
  }

  function list(count) {
    latest.replaceChildren(...dates.slice(-count).reverse().map(date => make('li', {}, make('button', { type: 'button', class: 'plain', onclick: () => go(date, true) }, words(date, { weekday: 'short', day: 'numeric', month: 'long', year: 'numeric' })), make('small', {}, all.get(date)[1] >= 9 ? `${bugs(all.get(date)[0])}, worst ${all.get(date)[1].toFixed(1)}` : 'no critical bug'))));
    more.hidden = count >= dates.length;
  }

  function birthday() {
    const number = make('select', { name: 'day' }, Array.from({ length: 31 }, (_, i) => make('option', { value: String(i + 1).padStart(2, '0') }, i + 1)));
    const month = make('select', { name: 'month' }, Array.from({ length: 12 }, (_, i) => make('option', { value: String(i + 1).padStart(2, '0') }, words(`2024-${String(i + 1).padStart(2, '0')}-01`, { month: 'long' }))));
    const answer = make('span', { role: 'status' });
    const form = make('form', { class: 'birthday', onsubmit: event => {
      event.preventDefault();
      const date = dates.findLast(each => each.endsWith(`${month.value}-${number.value}`));
      answer.textContent = date ? '' : `There is no ${number.selectedIndex + 1} ${month.selectedOptions[0].textContent}.`;
      if (date) go(date, true);
    } }, make('b', {}, 'What broke on your birthday?'), make('span', {}, make('label', {}, make('span', { class: 'unseen' }, 'Day'), number), make('label', {}, make('span', { class: 'unseen' }, 'Month'), month), make('button', { class: 'button' }, 'Look it up')), answer);
    return form;
  }

  async function go(date, move = false) {
    chosen = date;
    for (const cell of street.querySelectorAll('[aria-current], [tabindex="0"]')) { cell.removeAttribute('aria-current'); cell.tabIndex = -1; }
    const cell = cells.get(date);
    cell.setAttribute('aria-current', 'date');
    cell.tabIndex = 0;
    const house = cell.closest('.house');
    if (!move || house.offsetLeft < street.scrollLeft || house.offsetLeft + house.offsetWidth > street.scrollLeft + street.clientWidth) walk(date, move);
    say(date);
    here?.(date === last ? 'diary' : `diary/${date}`);
    await write(date);
    if (move) day.focus({ preventScroll: true });
  }

  async function write(date, whole = false) {
    const at = dates.indexOf(date);
    const [count, worst] = all.get(date);
    const step = (target, text) => target && make('button', { type: 'button', class: 'plain', onclick: () => go(target, true) }, text);
    const others = dates.filter(other => other !== date && other.slice(5) === date.slice(5)).reverse();
    const head = [
      make('h3', {}, long(date)),
      make('p', { class: 'turn' }, step(dates[at - 1], 'Day before'), step(dates[at + 1], 'Day after'), others.length > 0 && make('span', {}, 'The same day in ', others.map(other => make('button', { type: 'button', class: 'plain', onclick: () => go(other, true) }, other.slice(0, 4))))),
    ];
    const loading = setTimeout(() => day.replaceChildren(...head, make('p', { role: 'status' }, 'This page is loading.')), 250);
    try {
      const found = await page(date);
      if (chosen !== date) return;
      const shown = whole ? found.bugs : found.bugs.slice(0, FEW);
      const intro = found.note || (count === 1 ? `One critical bug was published on this day, with a score of ${worst.toFixed(1)}.` : count >= FULL ? `More critical bugs than fit on a page. These are the ${count} worst.` : `${count} critical bugs were published on this day.`);
      day.replaceChildren(...head, make('p', { class: 'intro' }, intro), make('ul', {}, shown.map(entry)), shown.length < found.bugs.length ? make('button', { type: 'button', class: 'button', onclick: async () => { await write(date, true); day.querySelectorAll('li a')[FEW]?.focus(); } }, `Show all ${found.bugs.length} bugs`) : '');
    } catch {
      if (chosen === date) day.replaceChildren(...head, make('p', {}, 'This page did not load. Check your connection, then try again.'), make('button', { type: 'button', class: 'button', onclick: () => write(date) }, 'Try again'));
    } finally {
      clearTimeout(loading);
    }
  }

  const under = event => event.target.closest?.('[data-date]')?.dataset.date;
  street.addEventListener('click', event => under(event) && go(under(event), true));
  street.addEventListener('pointerover', event => under(event) && say(under(event)));
  street.addEventListener('pointerleave', () => chosen && say(chosen));
  street.addEventListener('focusin', event => under(event) && say(under(event)));
  street.addEventListener('keydown', event => {
    const at = dates.indexOf(under(event));
    const next = { ArrowLeft: at - 1, ArrowRight: at + 1, ArrowUp: at - 7, ArrowDown: at + 7, PageUp: months(dates[at], -1), PageDown: months(dates[at], 1), Home: 0, End: dates.length - 1 }[event.key];
    if (at < 0 || next === undefined) return;
    event.preventDefault();
    if (next < 0) return;
    const target = cells.get(dates[Math.min(dates.length - 1, Math.max(0, next))]);
    for (const cell of street.querySelectorAll('[tabindex="0"]')) cell.tabIndex = -1;
    target.tabIndex = 0;
    target.focus({ preventScroll: true });
    const house = target.closest('.house');
    if (house.offsetLeft < street.scrollLeft || house.offsetLeft + house.offsetWidth > street.scrollLeft + street.clientWidth) walk(target.dataset.date, true);
  });

  if (!here) await go(last);
  return { show: date => go(all.has(date) ? date : last) };
}

export default (body, { here }) => diary(body, { here });
