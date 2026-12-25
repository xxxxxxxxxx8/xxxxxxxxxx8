// The seven projects: a list on the left and the chosen one on the right. On a phone, all of them below each other.
import { copy, make } from './make.js';

export default function work(body, { here }) {
  const pieces = new Map([...document.querySelectorAll('#work .piece')].map(({ id }) => [id, piece(id)]));
  const first = pieces.keys().next().value;
  const shown = make('div', { class: 'shown' }, [...pieces.values()].map(({ twin }) => twin));
  body.append(make('div', { class: 'projects' }, make('ul', { 'aria-label': 'Projects' }, [...pieces.values()].map(({ entry }) => make('li', {}, entry))), shown));

  function piece(id) {
    const source = document.getElementById(id);
    const twin = copy(`#${id}`);
    const title = source.querySelector('h3').textContent;
    if ('small' in source.dataset) {
      const go = twin.querySelector('.go');
      const direct = go.querySelector('.button');
      go.append(make('a', { href: direct.href, target: '_blank', rel: 'noopener' }, 'Open it in a new tab', make('span', { class: 'unseen' }, `: ${title}`)));
      for (const link of [direct, twin.querySelector('.frame')]) { link.href = `#/play/${id}`; link.removeAttribute('target'); }
    }
    const thumb = new URL(`../pictures/${id}-160.webp`, import.meta.url).href;
    const entry = make('button', { type: 'button', onclick: () => choose(id) }, make('img', { src: thumb, alt: '', width: 160, height: 100 }), make('b', {}, title), make('small', {}, source.dataset.short));
    return { twin, entry };
  }

  function choose(id) {
    for (const [name, { twin, entry }] of pieces) {
      twin.classList.toggle('on', name === id);
      entry.toggleAttribute('aria-current', false);
      if (name === id) entry.setAttribute('aria-current', 'true');
    }
    shown.scrollTop = 0;
    here(id === first ? 'work' : `work/${id}`);
  }

  return {
    show(id) {
      choose(pieces.has(id) ? id : first);
      if (pieces.has(id) && getComputedStyle(shown.previousElementSibling).display === 'none') pieces.get(id).twin.scrollIntoView();
    },
  };
}
