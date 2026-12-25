// A small demo inside a window. It runs in a frame that cannot touch this page.
import { make } from './make.js';

export default function play(body, { rest, rename }) {
  const source = document.querySelector(`#work .piece[data-small]#${CSS.escape(rest)}`);
  if (!source) return body.replaceChildren(make('p', { class: 'trouble' }, 'There is no such demo. The Work window lists all of them.'));
  const title = source.querySelector('h3').textContent;
  const address = source.querySelector('.button').href;
  rename(title);
  body.replaceChildren(
    make('p', {}, make('span', {}, 'Click into the picture to play.'), make('a', { href: address, target: '_blank', rel: 'noopener' }, 'Open it in a new tab')),
    make('iframe', { src: address, title: `${title}, running`, sandbox: 'allow-scripts allow-popups allow-popups-to-escape-sandbox', referrerpolicy: 'no-referrer' }),
  );
}
