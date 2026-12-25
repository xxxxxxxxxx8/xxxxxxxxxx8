// The way into the screen. The camera moves towards the monitor, and every layer grows as fast as its distance demands.
import { calm } from './make.js';

const DISTANCE = { far: 1.4, middle: 1, near: 0.84, front: 0.6 };
const STEPS = 32;
const ease = t => (t < 0.5 ? 2 ** (2.6 - 1) * t ** 2.6 : 1 - (2 - 2 * t) ** 2.6 / 2);

function plan(stage) {
  const room = stage.getBoundingClientRect();
  const unit = room.width / 1600;
  const grow = Math.max(innerWidth / 600, innerHeight / 324) / unit;
  const way = 1 - 1 / grow;
  const aside = innerWidth / 2 - (room.left + 1000 * unit);
  const down = innerHeight / 2 - (room.top + 394 * unit);
  return [...stage.children].map(layer => {
    const far = DISTANCE[layer.className];
    const frames = Array.from({ length: STEPS + 1 }, (_, step) => {
      const moved = ease(step / STEPS);
      const scale = far / Math.max(far - way * moved, 0.07);
      return {
        transform: `translate(${(aside * moved / far).toFixed(2)}px, ${(down * moved / far).toFixed(2)}px) scale(${scale.toFixed(4)})`,
        opacity: far < 0.7 ? Math.min(1, (1 - moved) * 12) : 1,
      };
    });
    return [layer, frames];
  });
}

let running = [];
function play(stage, options) {
  running = plan(stage).map(([layer, frames]) => layer.animate(frames, { fill: 'both', ...options }));
  return Promise.all(running.map(move => move.finished)).catch(() => {});
}

export const dive = stage => play(stage, { duration: calm() ? 0 : 1300 });
export const rise = async stage => {
  const moves = running;
  await play(stage, { duration: calm() ? 0 : 900, direction: 'reverse' });
  for (const move of [...moves, ...running]) move.cancel();
};
