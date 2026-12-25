// The desktop inside the screen: programs on the left, windows in the middle, the strip at the bottom.
import { calm, make, setting, style } from './make.js';

await style('computer');

const root = document.documentElement;
const narrow = matchMedia('(max-width: 759px)');
const APPS = {
  work: { title: 'Work', size: [1020, 668], load: () => import('./work.js') },
  guide: { title: 'Field guide', size: [1040, 690], load: () => import('./guide.js') },
  diary: { title: 'Bug diary', size: [1000, 720], load: () => import('./diary.js') },
  terminal: { title: 'Terminal', size: [760, 480], load: () => import('./terminal.js') },
  about: { title: 'About and contact', size: [760, 610], load: () => import('./about.js') },
  play: { title: 'Demo', size: [1040, 700], load: () => import('./play.js'), many: true },
};
const windows = new Map();
let order = [];
let opened = 0;
let fromDesktop = false;
let crawling;

const asset = path => new URL(`../${path}`, import.meta.url).href;
const field = make('div', { class: 'field', 'aria-hidden': 'true' });
const area = make('div', { class: 'windows' });
const tasks = make('ul', { class: 'tasks', 'aria-label': 'Open windows' });
const motion = make('button', { type: 'button', class: 'motion', onclick: () => stopMotion(!root.classList.contains('still')) });
const today = new Intl.DateTimeFormat('en-GB', { weekday: 'long', day: 'numeric', month: 'long' }).format(new Date());
const programs = Object.entries(APPS).filter(([, app]) => !app.many).map(([name, { title }]) =>
  make('li', {}, make('a', { href: `#/${name}` }, make('img', { src: asset(`icons/${name}.svg`), alt: '', width: 72, height: 72 }), make('span', {}, title))));
const desk = make('div', { id: 'computer', role: 'region', 'aria-label': 'The computer of the hunter', hidden: true },
  make('img', { class: 'wallpaper', src: asset('room/board.svg'), alt: '' }),
  make('img', { class: 'sinking', src: asset('room/prompt.svg'), alt: '' }),
  field,
  make('nav', { class: 'programs', 'aria-label': 'Programs' }, make('ul', {}, programs)),
  area,
  make('footer', { class: 'strip' },
    make('button', { type: 'button', class: 'leave', onclick: () => leave() }, 'Leave the computer'), tasks,
    make('a', { class: 'ask', href: '#/terminal/hunt', title: 'Opens the terminal and hides a bug in a few lines of code' }, '$ hunt --quietly'), motion,
    make('a', { class: 'today', href: '#/diary', title: 'Opens the bug diary' }, today)));
document.body.append(desk);

function stopMotion(stop) {
  root.classList.toggle('still', stop);
  setting('still', stop ? 'yes' : 'no');
  motion.textContent = stop ? 'Allow motion' : 'Stop the motion';
  crawl();
}

async function crawl() {
  const wanted = !desk.hidden && !calm();
  if (!wanted && !crawling) return;
  crawling ??= import('./crawlers.js');
  const { run, rest } = await crawling;
  if (!desk.hidden && !calm()) run(field, bug => show(`#/guide/${bug}`, true)); else rest();
}

export function leave() {
  history.pushState(null, '', location.pathname + location.search);
  dispatchEvent(new HashChangeEvent('hashchange'));
}

export function wake(hash, { first }) {
  desk.hidden = false;
  desk.classList.toggle('arriving', first && !calm());
  if (hash === '#/' && !windows.size && !narrow.matches) {
    hash = '#/work';
    history.replaceState(null, '', hash);
  }
  stopMotion(root.classList.contains('still'));
  show(hash);
}

export function sleep() {
  desk.hidden = true;
  crawl();
}

export function show(hash, push = false) {
  if (push && hash !== location.hash) history.pushState(null, '', hash);
  const [name, ...rest] = decodeURIComponent(hash).slice(2).split('/');
  fromDesktop = desk.classList.contains('home');
  desk.classList.toggle('home', !APPS[name]);
  if (APPS[name]) return open(name, rest.join('/'));
  if (narrow.matches || !order.length) programs[0].querySelector('a').focus({ preventScroll: true });
}

async function open(name, rest) {
  const app = APPS[name];
  const key = app.many ? `${name}/${rest}` : name;
  if (!windows.has(key)) windows.set(key, build(key, app));
  const item = windows.get(key);
  item.path = `${name}${rest ? `/${rest}` : ''}`;
  raise(item);
  if (!item.frame.contains(document.activeElement)) item.frame.focus({ preventScroll: true });
  try {
    item.program ??= app.load().then(program => program.default(item.body, { rest, rename: title => rename(item, title), here: path => { item.path = path; if (order.at(-1) === item) history.replaceState(null, '', `#/${path}`); } }));
    const program = await item.program;
    await program?.show?.(rest);
  } catch (error) {
    console.warn(error);
    item.program = null;
    item.body.replaceChildren(make('div', { class: 'trouble' }, make('p', {}, 'This window did not load. Check your connection, then try again.'), make('button', { type: 'button', class: 'button', onclick: () => { item.body.replaceChildren(); open(name, rest); } }, 'Try again')));
  }
}

function rename(item, title) {
  item.title.textContent = title;
  item.task.firstChild.textContent = title;
  item.pin.setAttribute('aria-label', `Move the window ${title} with the arrow keys`);
  item.less.setAttribute('aria-label', `Minimise ${title}`);
  item.close.setAttribute('aria-label', `Close ${title}`);
}

function build(key, app) {
  const id = `window-${key.replace(/\W/g, '-')}`;
  const item = { key };
  item.title = make('h2', { id });
  item.pin = make('button', { type: 'button', class: 'pin', title: 'Drag the bar, or press the arrow keys here' });
  item.less = make('button', { type: 'button', class: 'less', title: 'Minimise', onclick: () => minimise(item) });
  item.close = make('button', { type: 'button', class: 'close', title: 'Close', onclick: () => close(item) });
  item.body = make('div', { class: 'body' });
  const back = make('button', { type: 'button', class: 'back', onclick: () => (fromDesktop ? history.back() : show('#/', true)) }, 'Back to the desktop');
  const bar = make('header', {}, back, make('div', { class: 'name' }, item.pin, item.title), item.less, item.close);
  item.frame = make('section', { class: `window ${key.split('/')[0]}`, role: 'dialog', 'aria-labelledby': id, tabindex: -1 }, bar, item.body);
  item.task = make('li', {}, make('button', { type: 'button', onclick: () => (order.at(-1) === item && !item.frame.hidden ? minimise(item) : raise(item, true)) }));
  rename(item, app.title);
  drag(item, bar);
  item.frame.addEventListener('pointerdown', () => raise(item), true);
  item.frame.addEventListener('focusin', () => raise(item));
  const step = (opened++ % 5) * 30;
  const [width, height] = [Math.min(app.size[0], area.clientWidth - 24), Math.min(app.size[1], area.clientHeight - 24)];
  item.frame.style.width = `${width}px`;
  item.frame.style.height = `${height}px`;
  area.append(item.frame);
  tasks.append(item.task);
  // Every new window lies a little lower and further right than the last one, as long as there is room.
  const [right, bottom] = [area.clientWidth - width - 12, area.clientHeight - height - 12];
  const left = Math.min(132, Math.max(12, right));
  place(item, Math.min(right, left + Math.max(0, (area.clientWidth - left - width) / 2) + step), Math.min(bottom, Math.max(12, (area.clientHeight - height) / 2.6) + step * 0.8));
  if (!calm()) item.frame.animate([{ opacity: 0, transform: 'translateY(14px) scale(.97)' }, { opacity: 1, transform: 'none' }], { duration: 170, easing: 'ease-out' });
  return item;
}

function place(item, left, top) {
  const { offsetWidth: width } = item.frame;
  item.frame.style.left = `${Math.round(Math.min(area.clientWidth - 110, Math.max(110 - width, left)))}px`;
  item.frame.style.top = `${Math.round(Math.min(area.clientHeight - 48, Math.max(0, top)))}px`;
}

function drag(item, bar) {
  bar.addEventListener('pointerdown', event => {
    if (narrow.matches || event.button || event.target.closest('.less, .close')) return;
    const [x, y] = [event.clientX - item.frame.offsetLeft, event.clientY - item.frame.offsetTop];
    const move = ({ clientX, clientY }) => place(item, clientX - x, clientY - y);
    bar.setPointerCapture(event.pointerId);
    bar.classList.add('held');
    bar.addEventListener('pointermove', move);
    bar.addEventListener('lostpointercapture', () => { bar.removeEventListener('pointermove', move); bar.classList.remove('held'); }, { once: true });
  });
  item.pin.addEventListener('keydown', event => {
    const far = event.shiftKey ? 96 : 24;
    const [x, y] = { ArrowLeft: [-far, 0], ArrowRight: [far, 0], ArrowUp: [0, -far], ArrowDown: [0, far] }[event.key] ?? [];
    if (x === undefined) return;
    event.preventDefault();
    place(item, item.frame.offsetLeft + x, item.frame.offsetTop + y);
  });
}

function raise(item, focus = false) {
  item.frame.hidden = false;
  if (!narrow.matches) desk.classList.remove('home');
  if (order.at(-1) !== item) {
    order = [...order.filter(other => other !== item), item];
    order.forEach((other, layer) => { other.frame.style.zIndex = layer + 1; });
  }
  mark();
  if (focus) item.frame.focus({ preventScroll: true });
}

function mark() {
  const front = order.findLast(item => !item.frame.hidden);
  for (const item of windows.values()) {
    item.frame.classList.toggle('front', item === front);
    item.task.firstChild.setAttribute('aria-pressed', String(item === front));
  }
  const path = `#/${front?.path ?? ''}`;
  if (!desk.hidden && location.hash.startsWith('#/') && location.hash !== path && !desk.classList.contains('home')) history.replaceState(null, '', path);
  return front;
}

function minimise(item) {
  item.frame.hidden = true;
  order = [item, ...order.filter(other => other !== item)];
  mark();
  item.task.firstChild.focus();
}

function close(item) {
  const program = item.key.split('/')[0];
  item.program?.then?.(running => running?.stop?.());
  item.frame.remove();
  item.task.remove();
  windows.delete(item.key);
  order = order.filter(other => other !== item);
  const next = mark();
  if (next) next.frame.focus({ preventScroll: true });
  else (desk.querySelector(`.programs a[href="#/${program}"]`) ?? programs[0].querySelector('a')).focus();
}

addEventListener('resize', () => { for (const item of windows.values()) if (!item.frame.hidden) place(item, item.frame.offsetLeft, item.frame.offsetTop); });

// A click into the frame of a demo never reaches this page. The page only loses the focus.
addEventListener('blur', () => setTimeout(() => {
  const held = document.activeElement;
  const item = held?.tagName === 'IFRAME' && [...windows.values()].find(({ frame }) => frame.contains(held));
  if (item) raise(item);
}));
