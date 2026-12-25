// The six bugs, loose on the desktop. A foot stays where it was set down until the body has moved too far ahead of it.
import { make } from './make.js';
import { caught, remember } from './guide.js';

// Hip, two joints and foot of every right leg, in the measures of the drawings in bugs/. The left legs mirror them.
const KINDS = {
  'sql-injection': { body: 'mosquito', name: 'SQL injection', size: 0.43, speed: 120, flies: true },
  'stored-xss': { body: 'wasp', name: 'Stored cross-site scripting', size: 0.44, speed: 88, colour: '#ff8a3c', width: 5, legs: [[9, -40, 32, -58, 52, -44, 66, -74], [10, -28, 42, -26, 64, 0, 88, -4], [9, -14, 40, 14, 52, 58, 76, 88]] },
  'access-control': { body: 'bee', name: 'Broken access control', size: 0.45, speed: 66, colour: '#4a3a86', width: 7, legs: [[14, -40, 42, -60, 58, -46, 70, -70], [18, -24, 54, -26, 74, -2, 92, 0], [15, -8, 50, 18, 62, 54, 80, 76]] },
  'path-traversal': { name: 'Path traversal', speed: 30, worm: true },
  ssrf: { body: 'ant', name: 'Server-side request forgery', size: 0.45, speed: 96, colour: '#c2475a', width: 5.4, legs: [[8, -28, 36, -52, 56, -36, 72, -66], [8, -14, 48, -14, 72, 10, 94, 2], [7, 0, 40, 26, 62, 66, 84, 86]] },
  'mass-assignment': { body: 'tick', name: 'Mass assignment', size: 0.4, speed: 36, colour: '#8a3a5c', width: 6.4, legs: [[17, -46, 40, -74, 52, -96, 46, -114], [24, -34, 60, -48, 80, -66, 94, -64], [27, -20, 66, -12, 88, 2, 104, -2], [26, -6, 60, 22, 78, 48, 94, 52]] },
};
const REACH = 88;
const { PI, cos, hypot, max, min, random, sin } = Math;
const between = (low, high) => low + random() * (high - low);
const near = (angle, other) => ((other - angle + PI) % (2 * PI) + 2 * PI) % (2 * PI) - PI;
const loose = new Set();
const pictures = new Map();
const pointer = { x: -999, y: -999 };
let field;
let opened;
let waiting;
let frame;
let before;

function picture(name) {
  if (!pictures.has(name)) pictures.set(name, Object.assign(new Image(), { src: new URL(`../bugs/${name}`, import.meta.url).href }));
  const image = pictures.get(name);
  return image.complete && image.naturalWidth ? image : null;
}

class Bug {
  constructor(id) {
    Object.assign(this, KINDS[id], { id, time: random() * 9, calm: between(2, 5), pause: 0, flight: 0, tired: 0 });
    this.canvas = make('canvas', { class: 'loose', title: 'Catch it' });
    this.ratio = min(2, devicePixelRatio || 1);
    this.canvas.width = this.canvas.height = REACH * 2 * this.ratio;
    this.pen = this.canvas.getContext('2d');
    this.canvas.addEventListener('pointerdown', event => { event.stopPropagation(); this.caught(); });
    const { clientWidth: width, clientHeight: height } = field;
    const [from, to] = [0, 1, 2, 3].sort(() => random() - 0.5);
    const edge = side => [[-60, between(0.15, 0.85) * height], [width + 60, between(0.15, 0.85) * height], [between(0.15, 0.85) * width, -60], [between(0.15, 0.85) * width, height + 60]][side];
    [this.x, this.y] = edge(from);
    this.goal = edge(to);
    this.turn = Math.atan2(this.goal[0] - this.x, this.y - this.goal[1]);
    if (this.legs) this.feet = this.legs.flatMap((leg, row) => [1, -1].map(side => ({ leg: leg.map((v, i) => (i % 2 ? v : v * side) * this.size), team: (row + (side > 0)) % 2, step: 1 })));
    if (this.worm) this.dig(width, height);
    field.append(this.canvas);
  }

  away(points) {
    const [c, s] = [cos(this.turn), sin(this.turn)];
    return [this.x + points[0] * c - points[1] * s, this.y + points[0] * s + points[1] * c];
  }

  move(dt) {
    this.time += dt;
    if (this.worm) { this.way += this.speed * dt; return this.way < this.path.length + 110; }
    const distance = hypot(pointer.x - this.x, pointer.y - this.y);
    this.tired -= dt;
    if (distance < 105 && this.tired <= 0) { this.flight = 0.55; this.tired = 2.4; this.pause = 0; }
    let pace = 0;
    let wish = Math.atan2(this.goal[0] - this.x, this.y - this.goal[1]) + 0.75 * sin(this.time * 0.9) + 0.4 * sin(this.time * 2.3);
    if (this.flight > 0) {
      this.flight -= dt;
      pace = 2.7;
      wish = Math.atan2(this.x - pointer.x, pointer.y - this.y);
      if (this.flight <= 0) this.pause = 1.5;
    } else if (this.pause > 0) this.pause -= dt;
    else {
      pace = 1;
      this.calm -= dt;
      if (this.calm < 0) { this.calm = between(2.5, 6); this.pause = between(0.5, 2); }
    }
    this.pace = (this.pace ?? pace) + (pace - (this.pace ?? pace)) * min(1, dt * 9);
    this.turn += near(this.turn, wish) * min(1, dt * (this.flight > 0 ? 12 : 1.8)) * min(1, this.pace);
    this.x += sin(this.turn) * this.speed * this.pace * dt;
    this.y -= cos(this.turn) * this.speed * this.pace * dt;
    if (this.feet) this.walk(dt);
    return hypot(this.goal[0] - this.x, this.goal[1] - this.y) > 40 && this.x > -140 && this.y > -140 && this.x < field.clientWidth + 140 && this.y < field.clientHeight + 140;
  }

  walk(dt) {
    const busy = [0, 1].map(team => this.feet.some(foot => foot.team === team && foot.step < 1));
    const ahead = this.speed * this.pace * 0.09;
    for (const foot of this.feet) {
      const home = this.away([foot.leg[6], foot.leg[7] - ahead]);
      foot.at ??= this.away([foot.leg[6], foot.leg[7] + between(-8, 8)]);
      if (foot.step < 1) {
        foot.step = min(1, foot.step + dt * (7 + 6 * this.pace));
        foot.at = foot.from.map((v, i) => v + (home[i] - v) * foot.step);
      } else if (!busy[1 - foot.team] && hypot(home[0] - foot.at[0], home[1] - foot.at[1]) > 34 * this.size) {
        foot.from = foot.at;
        foot.step = 0;
      }
    }
  }

  draw() {
    const { pen, ratio } = this;
    pen.setTransform(ratio, 0, 0, ratio, 0, 0);
    pen.clearRect(0, 0, REACH * 2, REACH * 2);
    pen.lineCap = pen.lineJoin = 'round';
    if (this.worm) return this.drawWorm();
    this.canvas.style.transform = `translate(${this.x - REACH}px, ${this.y - REACH}px)`;
    pen.translate(REACH, REACH);
    if (this.feet) this.drawLegs();
    const image = picture(`${this.body}.svg${this.feet ? '#body' : ''}`);
    if (!image) return;
    const side = 240 * this.size;
    const height = this.flies ? 6 + 5 * min(1, this.pace) + 3 * sin(this.time * 3) * min(1, this.pace) : 0;
    pen.fillStyle = 'rgb(2 10 20 / .38)';
    pen.save();
    pen.translate(4 + height * 0.9, 6 + height * 1.5);
    pen.rotate(this.turn);
    pen.beginPath();
    pen.ellipse(0, side * 0.04, side * (this.flies ? 0.2 : 0.13), side * 0.3, 0, 0, 7);
    pen.fill();
    pen.restore();
    pen.translate(0, -height);
    pen.rotate(this.turn + (this.flies ? 0.1 * sin(this.time * 5) * this.pace : 0));
    if (this.flies && this.pace > 0.2) this.drawBlur(side);
    pen.drawImage(image, -side / 2, -side / 2, side, side);
  }

  drawLegs() {
    const { pen } = this;
    const lines = this.feet.map(({ leg, at, step }) => {
      const hip = this.away(leg);
      const [fx, fy, hx, hy] = [at[0] - hip[0], at[1] - hip[1], leg[6] - leg[0], leg[7] - leg[1]];
      const size = hx * hx + hy * hy;
      const lift = 1 - 0.16 * sin(step * PI);
      const [c, s] = [(fx * hx + fy * hy) / size * lift, (fy * hx - fx * hy) / size * lift];
      return [0, 2, 4, 6].map(i => { const [x, y] = [leg[i] - leg[0], leg[i + 1] - leg[1]]; return [hip[0] - this.x + x * c - y * s, hip[1] - this.y + x * s + y * c]; });
    });
    for (const [colour, more] of [['#170f36', 2.6], [this.colour, 0]]) {
      pen.strokeStyle = colour;
      for (const line of lines) {
        for (let i = 0; i < 3; i += 1) {
          pen.lineWidth = this.width * this.size * (1 - 0.2 * i) + more;
          pen.beginPath();
          pen.moveTo(...line[i]);
          pen.lineTo(...line[i + 1]);
          pen.stroke();
        }
      }
    }
  }

  drawBlur(side) {
    const { pen } = this;
    pen.fillStyle = 'rgb(214 208 250 / .28)';
    for (const way of [-1, 1]) {
      pen.beginPath();
      pen.ellipse(way * side * 0.17, side * 0.02, side * 0.21, side * 0.1, way * (0.5 + 0.35 * sin(this.time * 40)), 0, 7);
      pen.fill();
    }
  }

  // The woodworm comes out of one hole, eats its way through a curve and leaves through another.
  dig(width, height) {
    this.path = [];
    let [x, y, turn] = [between(0.25, 0.75) * width, between(0.25, 0.75) * height, random() * 2 * PI];
    const length = between(210, 340);
    for (let way = 0; way < length; way += 1) {
      this.path.push([x, y]);
      if (x < 90 || y < 90 || x > width - 90 || y > height - 90) turn += near(turn, Math.atan2(height / 2 - y, width / 2 - x)) * 0.05;
      turn += 0.022 * sin(way / 31 + this.time) + 0.012 * sin(way / 13);
      x += cos(turn);
      y += sin(turn);
    }
    this.way = 0;
    this.hole(this.path[0]);
  }

  hole([x, y]) {
    const hole = make('i', { class: 'hole' });
    hole.style.transform = `translate(${x - 17}px, ${y - 15}px)`;
    field.prepend(hole);
    hole.animate([{ opacity: 0 }, { opacity: 1, offset: 0.02 }, { opacity: 1, offset: 0.9 }, { opacity: 0 }], 32000).finished.then(() => hole.remove(), () => {});
  }

  drawWorm() {
    const { pen, path } = this;
    if (this.way > path.length - 16 && !this.left) { this.left = true; this.hole(path.at(-1)); }
    const [ring, jaws] = [picture('ring.svg'), picture('jaws.svg')];
    const at = way => path[Math.round(way)];
    const middle = at(min(path.length - 1, max(0, this.way - 45)));
    [this.x, this.y] = middle;
    this.canvas.style.transform = `translate(${this.x - REACH}px, ${this.y - REACH}px)`;
    if (!ring || !jaws) return;
    pen.translate(REACH - this.x, REACH - this.y);
    for (let i = 9; i >= 0; i -= 1) {
      const wave = sin(this.time * 6 - i * 0.8);
      const way = this.way - 9 - i * 9.6 - wave * 1.8;
      const spot = way >= 0 && at(way);
      if (!spot) continue;
      const side = (25 - i * 0.7) * (1 - 0.05 * wave);
      pen.drawImage(ring, spot[0] - side / 2, spot[1] - side / 2, side, side);
    }
    const spot = at(this.way);
    if (!spot) return;
    const back = at(max(0, this.way - 6));
    pen.translate(...spot);
    pen.rotate(Math.atan2(spot[1] - back[1], spot[0] - back[0]));
    pen.drawImage(jaws, -17, -17 + sin(this.time * 9), 34, 34);
  }

  caught() {
    remember(this.id);
    const label = make('b', { class: 'label' }, `${this.name}, caught`);
    label.style.transform = `translate(calc(${min(field.clientWidth - 150, max(150, this.x))}px - 50%), ${max(12, this.y - 70)}px)`;
    field.append(label);
    label.animate([{ opacity: 0 }, { opacity: 1, offset: 0.1 }, { opacity: 1, offset: 0.8 }, { opacity: 0 }], 1900).finished.then(() => label.remove(), () => {});
    this.leave();
    setTimeout(opened, 420, this.id);
  }

  leave() {
    loose.delete(this);
    this.canvas.remove();
    plan(between(18, 34));
  }
}

function plan(seconds) {
  clearTimeout(waiting);
  if (field) waiting = setTimeout(() => (document.hidden || !field.offsetParent && !field.clientWidth ? plan(8) : loose.size || release()), seconds * 1000);
}

export function release() {
  if (!field || loose.size > 2) return;
  const out = new Set([...loose].map(bug => bug.id));
  const all = Object.keys(KINDS).filter(id => !out.has(id));
  const fresh = all.filter(id => !caught()[id]);
  const from = fresh.length ? fresh : all;
  loose.add(new Bug(from[Math.floor(random() * from.length)]));
  if (!frame) { before = performance.now(); frame = requestAnimationFrame(tick); }
}

function tick(now) {
  const dt = min(0.05, (now - before) / 1000);
  before = now;
  for (const bug of [...loose]) if (bug.move(dt)) bug.draw(); else bug.leave();
  frame = loose.size ? requestAnimationFrame(tick) : null;
}

const follow = event => {
  if (event.pointerType !== 'mouse' || !field) return;
  const box = field.getBoundingClientRect();
  const free = event.target === field || event.target.classList?.contains('loose') || event.target.id === 'computer';
  [pointer.x, pointer.y] = free ? [event.clientX - box.left, event.clientY - box.top] : [-999, -999];
};

export function run(where, open) {
  if (field) return;
  [field, opened] = [where, open];
  addEventListener('pointermove', follow, { passive: true });
  plan(between(5, 9));
}

export function rest() {
  clearTimeout(waiting);
  cancelAnimationFrame(frame);
  frame = null;
  loose.clear();
  field?.replaceChildren();
  field = null;
  removeEventListener('pointermove', follow);
}
