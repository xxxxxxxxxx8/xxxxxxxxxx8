// A small terminal. Its files are the same words as on the page, and everything it prints is text.
import { calm, make } from './make.js';
import { known, newest, page, summary } from './diary.js';
import { leave, show } from './computer.js';
import { HIDDEN } from './hunt.js';

const text = node => node.innerText?.trim() || node.textContent.replace(/\s+/g, ' ').trim();
const words = selector => [...document.querySelectorAll(selector)].map(part => part.textContent.replace(/\s+/g, ' ').trim());
const projects = [...document.querySelectorAll('#work .piece')].map(piece => piece.id);
const bugs = [...document.querySelectorAll('#guide .bug')].map(bug => bug.id);
const title = id => document.querySelector(`[id="${id}"] h3`).textContent;
const link = (address, label = address) => make('a', { href: address, target: '_blank', rel: 'noopener' }, label);

const file = {
  about: () => words('#about .words > p:not(.go)').slice(0, 2),
  contact: () => [...words('#about .words > p:not(.go)').slice(2), link('https://github.com/xxxxxxxxxx8')],
  project: id => {
    const piece = document.querySelector(`[id="${id}"]`);
    const [tryIt, code] = piece.querySelectorAll('.go a');
    return [title(id), text(piece.querySelector('.words > p')), `Made with ${text(piece.querySelector('.made'))}.`, make('span', {}, 'Try it: ', link(tryIt.href)), make('span', {}, 'Code: ', link(code.href))];
  },
  bug: id => {
    const parts = [...document.querySelectorAll(`[id="${id}"] .words > :is(h4, p)`)].map(text);
    return [title(id), ...parts];
  },
};
const FILES = {
  'about.txt': file.about,
  'contact.txt': file.contact,
  ...Object.fromEntries(projects.map(id => [`work/${id}.txt`, () => file.project(id)])),
  ...Object.fromEntries(bugs.map(id => [`guide/${id}.txt`, () => file.bug(id)])),
};
const PLACES = { work: '#/work', guide: '#/guide', diary: '#/diary', about: '#/about', contact: '#/about', lab: 'https://xxxxxxxxxx8.github.io/Web_vulnb/', github: 'https://github.com/xxxxxxxxxx8' };

export default function terminal(body, { rest }) {
  const past = [];
  let at = 0;
  let quiz = null;
  const log = make('div', { class: 'log', role: 'log', 'aria-label': 'Output' });
  const input = make('input', { type: 'text', 'aria-label': 'Command', autocomplete: 'off', autocapitalize: 'off', spellcheck: 'false', enterkeyhint: 'go' });
  const prompt = make('span', { 'aria-hidden': 'true' }, 'guest@den:~$ ');
  const form = make('form', { onsubmit: event => { event.preventDefault(); const line = input.value; input.value = ''; run(line); } }, prompt, input);
  body.append(make('div', { class: 'shell' }, log, form));
  body.addEventListener('click', event => { if (!event.target.closest('a, button, input') && !String(getSelection())) input.focus(); });

  const say = (...parts) => { log.append(make('p', {}, ...parts)); body.scrollTop = body.scrollHeight; };
  const command = line => make('button', { type: 'button', onclick: () => { run(line); input.focus({ preventScroll: true }); } }, line);

  const COMMANDS = {
    help: ['', 'shows this list', () => {
      for (const [name, [use, what]] of Object.entries(COMMANDS)) log.append(make('p', { class: 'pair' }, make('span', {}, command(name), use && ` ${use}`), make('span', { class: 'what' }, what)));
      say('Tab completes what you type, and the arrow keys bring back earlier commands. On an empty line, Tab moves on as usual.');
    }],
    ls: ['folder', 'lists the files here or in a folder', (where = '') => {
      const path = resolve(where);
      if (path === null) return outside();
      if (/^diary/.test(path)) return pages(path);
      const inside = Object.keys(FILES).filter(name => !path || name.startsWith(`${path}/`)).map(name => name.slice(path ? path.length + 1 : 0).replace(/\/.*/, '/'));
      if (!inside.length) return say(FILES[path] ? path : `There is no folder called ${where}.`);
      say([...new Set([...inside, ...(path ? [] : ['diary/'])])].sort((a, b) => b.endsWith('/') - a.endsWith('/') || (a < b ? -1 : 1)).flatMap(name => [name.endsWith('/') ? command(`ls ${path ? `${path}/` : ''}${name.slice(0, -1)}`) : command(`cat ${path ? `${path}/` : ''}${name}`), make('br')]));
    }],
    cat: ['file', 'prints a file', async (name = '') => {
      const path = resolve(name);
      if (!name) return say('Which file? For example ', command('cat about.txt'));
      if (path === null) return outside();
      const date = path.match(/^diary\/\d{4}\/(\d{4}-\d\d-\d\d)\.md$/)?.[1];
      if (date) return COMMANDS.diary[2](date);
      if (!FILES[path]) return say(`There is no file called ${name}. `, command('ls'), ' shows what there is.');
      for (const line of FILES[path]()) say(line);
    }],
    open: ['name', 'opens a window, a project, a bug or a day', (name = '') => {
      const id = name.toLowerCase().replace(/\.(txt|md)$/, '').replace(/^.*\//, '');
      const target = PLACES[id] ?? (projects.includes(id) ? `#/work/${id}` : bugs.includes(id) ? `#/guide/${id}` : /^\d{4}-\d\d-\d\d$/.test(id) ? `#/diary/${id}` : null);
      if (!target) return say(name ? `Nothing here is called ${name}. ` : 'What should open? ', 'You can open work, guide, diary, about, lab, github, or any name that ls shows.');
      if (target.startsWith('#')) { say(`Opening ${id}.`); return show(target, true); }
      say(link(target));
    }],
    hunt: ['--quietly', 'lets a bug out on the desktop; with --quietly, hides one in a few lines of code', async (option = '') => {
      if (/^(-q|--quietly)$/.test(option)) return start();
      if (option) return say(`hunt does not know ${option}. It knows `, command('hunt --quietly'));
      if (calm()) return say('Motion is switched off, so the bugs stay where they are. ', command('hunt --quietly'), ' works without it.');
      const { release } = await import('./crawlers.js');
      release();
      say('One of the six is loose on the desktop. Click it to catch it. If windows are in the way, move them.');
    }],
    diary: ['2024-03-29', 'prints a day of the bug diary; without a day, the newest', async date => {
      const all = await known();
      const day = date ?? await newest();
      if (!/^\d{4}-\d\d-\d\d$/.test(day)) return say('A day looks like this: ', command('diary 2024-03-29'));
      if (!all.has(day)) return say(`The diary has no page for ${day}. It goes from ${[...all.keys()][0]} to ${await newest()}.`);
      const found = await page(day);
      say(`${day}: ${summary(all.get(day))}.`);
      for (const { id, score, text: what, used } of found.bugs.slice(0, 6)) say(`${score.padEnd(5)}`, link(`https://nvd.nist.gov/vuln/detail/${id}`, id), ` ${what}`, used && ' Used in attacks.');
      if (found.bugs.length > 6) say(`${found.bugs.length - 6} more are in the diary: `, command(`open ${day}`));
    }],
    whoami: ['', 'tells you who you are here', () => say('You are a guest. The computer belongs to xxxxxxxxxx8, bug hunter and penetration tester.')],
    clear: ['', 'empties the screen', () => log.replaceChildren()],
    exit: ['', 'leaves the computer', () => leave()],
  };
  const HIDDEN_COMMANDS = {
    cd: () => say('This terminal stays in one folder. ', command('ls work'), ' looks into another one.'),
    sudo: () => say('You are a guest, and nothing here needs root.'),
    rm: () => say('Nothing is deleted. No command here can delete anything.'),
    pwd: () => say('/home/guest'),
    echo: (...rest) => say(rest.join(' ')),
    man: name => COMMANDS[name] ? say(`${name} ${COMMANDS[name][1]}.`) : COMMANDS.help[2](),
    history: () => past.slice().reverse().forEach(line => say(line)),
  };

  function outside() {
    say('That path ends outside of this folder, so the answer is no. The lab has a page that forgot to check: ', command('open path-traversal'));
  }

  function resolve(name) {
    const parts = [];
    for (const part of name.replace(/^(~|\/home\/guest)(?=\/|$)/, '').split('/')) {
      if (part === '..') { if (!parts.pop()) return null; } else if (part && part !== '.') parts.push(part);
    }
    return name.startsWith('/') && !name.startsWith('/home/guest') ? null : parts.join('/');
  }

  async function pages(path) {
    const year = path.match(/^diary\/(\d{4})$/)?.[1];
    const dates = [...(await known()).keys()];
    const own = dates.filter(date => date.startsWith(year));
    if (path === 'diary') return say([...new Set(dates.map(date => date.slice(0, 4)))].flatMap(each => [command(`ls diary/${each}`), make('br')]));
    if (!own.length) return say(`There is no folder called ${path}.`);
    say(`${own.length} pages, from ${own[0]}.md to ${own.at(-1)}.md. This prints one: `, command(`cat diary/${year}/${own.at(-1)}.md`));
  }

  function start() {
    quiz = { left: HIDDEN.map((each, i) => i).sort(() => Math.random() - 0.5), right: 0, asked: 0 };
    say('Every piece of code hides one of the six bugs, or none. Type its number. Type stop to end the hunt.');
    ask();
  }

  function ask() {
    if (!quiz.left.length) return end();
    quiz.now = HIDDEN[quiz.left.pop()];
    quiz.asked += 1;
    log.append(make('pre', {}, make('code', {}, quiz.now.code)));
    say(make('span', { class: 'answers' }, [...bugs, 'none'].map((id, i) => make('button', { type: 'button', onclick: () => { run(String(i + 1)); input.focus({ preventScroll: true }); } }, `${i + 1} ${id === 'none' ? 'No bug at all' : title(id)}`))));
    prompt.textContent = 'Which bug? ';
  }

  function answer(line) {
    if (/^(stop|exit|quit|q)$/i.test(line)) return end(true);
    const all = [...bugs, 'none'];
    const guess = all[Number(line) - 1] ?? all.find(id => line.length > 2 && (id.includes(line.toLowerCase()) || (id !== 'none' && title(id).toLowerCase().includes(line.toLowerCase()))));
    if (!guess) return say('Type a number from 1 to 7, or stop.');
    const { bug, why } = quiz.now;
    const right = guess === bug;
    quiz.right += right;
    say(make('b', { class: right ? 'right' : 'wrong' }, right ? 'Caught.' : bug === 'none' ? 'There is no bug in this one.' : `It is ${title(bug)}.`), ` ${why} `, bug !== 'none' && command(`open ${bug}`));
    ask();
  }

  function end(early) {
    const asked = quiz.asked - Boolean(early);
    if (asked) say(`You got ${quiz.right} of ${asked} right.`);
    quiz = null;
    prompt.textContent = 'guest@den:~$ ';
  }

  async function run(line) {
    const typed = line.trim();
    say(make('span', { class: 'typed' }, prompt.textContent, typed));
    if (!typed) return;
    if (past[0] !== typed) past.unshift(typed);
    at = 0;
    if (quiz && !/^(open|help|clear)\b/.test(typed)) return answer(typed);
    const [name, ...rest] = typed.split(/\s+/);
    try {
      if (Object.hasOwn(COMMANDS, name)) await COMMANDS[name][2](...rest);
      else if (Object.hasOwn(HIDDEN_COMMANDS, name)) HIDDEN_COMMANDS[name](...rest);
      else if (/['"]\s*(or|and|union|;|--)/i.test(typed)) say('A quote, good instinct. There is no database here, but there is one in the lab: ', command('open sql-injection'));
      else if (/<\w+/.test(typed)) say('This terminal shows text as text. A page that does not: ', command('open stored-xss'));
      else say(`${name} is not a command here. `, command('help'), ' lists the ones that are.');
    } catch (error) {
      console.warn(error);
      say('That did not load. Check your connection, then try again.');
    }
  }

  function complete() {
    const [name, ...rest] = input.value.split(/\s+/);
    const word = rest.at(-1) ?? name;
    const folder = word.replace(/[^/]*$/, '');
    const files = [...Object.keys(FILES), 'diary/'];
    const near = [...new Set(files.filter(path => path.startsWith(folder)).map(path => folder + path.slice(folder.length).replace(/\/.*/, '/')))];
    const from = !rest.length ? Object.keys(COMMANDS) : name === 'open' ? [...Object.keys(PLACES), ...projects, ...bugs] : name === 'hunt' ? ['--quietly'] : ['cat', 'ls'].includes(name) ? near : [];
    const fits = from.filter(each => each.startsWith(word) && each !== word);
    if (!fits.length) return false;
    let same = fits[0];
    while (!fits.every(each => each.startsWith(same))) same = same.slice(0, -1);
    if (same === word) { say(make('span', { class: 'typed' }, prompt.textContent, input.value)); say(fits.join('   ')); }
    input.value = input.value.slice(0, input.value.length - word.length) + same + (fits.length === 1 && !same.endsWith('/') ? ' ' : '');
    return true;
  }

  input.addEventListener('keydown', event => {
    if (event.key === 'Tab' && !event.shiftKey && input.value.trim() && complete()) event.preventDefault();
    if (event.key === 'ArrowUp' && at < past.length) { input.value = past[at++]; event.preventDefault(); }
    else if (event.key === 'ArrowDown' && at > 0) { at -= 1; input.value = past[at - 1] ?? ''; event.preventDefault(); }
  });

  if (rest !== 'hunt') say('This is a small terminal with real commands. ', command('help'), ' lists them.');
  return {
    show(way) {
      if (!matchMedia('(pointer: coarse)').matches) input.focus({ preventScroll: true });
      if (way === 'hunt' && !quiz) run('hunt --quietly');
    },
  };
}
