// Small helpers that every part of the page uses.
export function make(tag, attributes = {}, ...children) {
  const element = document.createElement(tag);
  for (const [name, value] of Object.entries(attributes)) {
    if (name.startsWith('on')) element.addEventListener(name.slice(2), value);
    else if (value === true) element.setAttribute(name, '');
    else if (value !== false && value != null) element.setAttribute(name, value);
  }
  element.append(...children.flat().filter(child => child != null && child !== false));
  return element;
}

// Some browsers refuse storage. The page then simply forgets.
export function setting(name, value) {
  try {
    if (value === undefined) return localStorage.getItem(`den.${name}`);
    localStorage.setItem(`den.${name}`, value);
  } catch { /* nothing to keep it in */ }
  return value ?? null;
}

const less = matchMedia('(prefers-reduced-motion: reduce)');
export const calm = () => less.matches || document.documentElement.classList.contains('still');

// The windows show the same words as the page. Ids stay unique, and links to other sites open next to this one.
export function copy(selector) {
  const twin = document.querySelector(selector).cloneNode(true);
  for (const part of [twin, ...twin.querySelectorAll('[id]')]) part.removeAttribute('id');
  for (const link of twin.querySelectorAll('a[href^="https:"]')) Object.assign(link, { target: '_blank', rel: 'noopener' });
  for (const picture of twin.querySelectorAll('img')) picture.loading = 'lazy';
  return twin;
}

const sheets = new Map();
export function style(name) {
  if (!sheets.has(name)) {
    const link = make('link', { rel: 'stylesheet', href: new URL(`../css/${name}.css`, import.meta.url).href });
    sheets.set(name, new Promise((resolve, reject) => { link.onload = resolve; link.onerror = () => { sheets.delete(name); link.remove(); reject(new Error(`${name}.css did not load`)); }; }));
    document.head.append(link);
  }
  return sheets.get(name);
}
