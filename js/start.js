// The first view: the room, and the way into the computer and out again.
import { dive, rise } from './dive.js';
import { setting } from './make.js';

const root = document.documentElement;
const page = document.querySelector('#page');
const enter = document.querySelector('#enter');
const stage = document.querySelector('#stage');
let inside = false;
let computer;

const load = () => computer ??= import('./computer.js').catch(error => { computer = null; throw error; });
const wanted = () => location.hash.startsWith('#/');

async function goIn(quick) {
  inside = true;
  const { scrollY: height } = window;
  root.classList.add('inside');
  document.body.scrollTop = height;
  page.inert = true;
  const ready = load();
  const arrived = quick ? null : dive(stage);
  try {
    const { wake } = await ready;
    await arrived;
    if (!inside) return;
    wake(location.hash, { first: !quick });
  } catch {
    inside = false;
    history.replaceState(null, '', location.pathname);
    settle();
    enter.textContent = 'Try again to enter the computer';
    enter.nextElementSibling.nextElementSibling.textContent = 'The computer did not load. Check your connection.';
  }
}

async function goOut() {
  inside = false;
  const { sleep } = await load();
  sleep();
  document.body.scrollTop = 0;
  await rise(stage);
  if (!inside) settle();
  enter.focus({ preventScroll: true });
}

function settle() {
  root.classList.remove('inside');
  page.inert = false;
}

addEventListener('hashchange', () => {
  if (wanted() && !inside) goIn(false);
  else if (wanted()) load().then(({ show }) => show(location.hash));
  else if (inside) goOut();
});

addEventListener('keydown', event => {
  if (event.defaultPrevented || event.ctrlKey || event.altKey || event.metaKey) return;
  if (event.key === 'Escape' && inside) location.hash = '';
  if (event.key === 'Enter' && !inside && document.activeElement === document.body && scrollY < innerHeight / 2) location.hash = '#/';
});

stage.classList.add('door');
stage.addEventListener('click', () => { location.hash = '#/'; });
for (const part of document.querySelectorAll('.ways [hidden]')) part.hidden = false;
root.classList.toggle('still', setting('still') === 'yes');
if (wanted()) goIn(true);
else requestIdleCallback?.(load, { timeout: 4000 });

new IntersectionObserver(async ([entry], watch) => {
  if (!entry.isIntersecting) return;
  watch.disconnect();
  const { diary } = await import('./diary.js');
  diary(document.querySelector('#diary-here'));
}, { rootMargin: '600px' }).observe(document.querySelector('#diary'));
