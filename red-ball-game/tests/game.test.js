import test from 'node:test';
import assert from 'node:assert/strict';
import { BALL, STEP } from '../src/config.js';
import { LEVELS } from '../src/levels/index.js';
import { World } from '../src/world.js';
import { createBot, idle } from './bot.js';

const press = (o) => ({ ...idle, ...o });
const make = (x, y) => {
  const w = new World(LEVELS[0]);
  if (x !== undefined) {
    y ??= w.terrain.heightAt(x) - BALL.r;
    Object.assign(w.ball, { x, y, px: x, py: y });
  }
  run(w, 0.1);
  return w;
};
/** Runs for `seconds`; `input` may be an object or a function of (world, t). */
function run(w, seconds, input = idle, each) {
  const n = Math.round(seconds / STEP);
  for (let i = 0; i < n; i++) {
    w.step(STEP, typeof input === 'function' ? input(w, i * STEP) : input);
    each?.(w);
  }
  return w;
}
const seen = (w, type) => w.events.filter((e) => e.type === type);
const tap = (hold) => (_, t) => press({ jump: t < hold, jumpPressed: t === 0 });

for (const level of LEVELS) {
  test(`"${level.name}" can be finished with the normal controls`, () => {
    const w = new World(level);
    w.lives = 3;
    const bot = createBot();
    const log = [];
    for (let t = 0; t < 240 && w.state !== 'won' && w.state !== 'over'; t += STEP) {
      w.step(STEP, bot(w));
      for (const e of w.events.splice(0)) if (e.type === 'die') log.push(`${e.cause}@${Math.round(e.x)}`);
    }
    assert.equal(w.state, 'won', `stopped at x=${Math.round(w.ball.x)} y=${Math.round(w.ball.y)}; deaths: ${log}`);
    console.log(`  ${level.name}: ${w.time.toFixed(1)}s, deaths: ${log.join(' ') || 'none'}`);
  });
}

test('ball rests still on flat ground and on hills', () => {
  for (const x of [200, 760, 1100, 7000]) {
    const w = run(make(x), 0.3);
    const at = w.ball.x;
    run(w, 2);
    assert.ok(Math.abs(w.ball.x - at) < 1, `slid ${w.ball.x - at} from ${x}`);
    assert.ok(w.ball.grounded);
  }
});

test('movement is quick to start, stop and reverse', () => {
  const w = make(150);
  run(w, 0.2, press({ right: true }));
  assert.ok(w.ball.vx > BALL.maxSpeed * 0.95);
  run(w, 0.3);
  assert.ok(Math.abs(w.ball.vx) < 1);
  run(w, 0.2, press({ right: true }));
  run(w, 0.12, press({ left: true }));
  assert.ok(w.ball.vx < 0);
});

test('hills give a boost but never runaway speed', () => {
  let top = 0;
  run(make(6800), 1, press({ right: true }), (w) => { top = Math.max(top, w.ball.vx); });
  const w = make(1750, -400);
  run(w, 1.5, press({ right: true }), () => { top = Math.max(top, w.ball.vx); });
  assert.ok(top <= BALL.topSpeed * 1.06, `reached ${top}`);
});

test('holding jump goes higher than tapping it', () => {
  const height = (hold) => {
    const w = make(300);
    let top = 0;
    run(w, 1, tap(hold), () => { top = Math.min(top, w.ball.y + BALL.r); });
    return -top;
  };
  assert.ok(height(1) > 145 && height(1) < 165, `full jump ${height(1)}`);
  assert.ok(height(0.05) < 90, `tap ${height(0.05)}`);
});

test('coyote time and jump buffering', () => {
  const w = make(2340);
  run(w, 1, press({ right: true }), () => {});
  const c = make(2300);
  let done = false;
  run(c, 0.6, (q) => {
    const go = !done && !q.ball.grounded && q.ball.air > 0.04;
    if (go) done = true;
    return press({ right: true, jump: done, jumpPressed: go });
  });
  assert.equal(seen(c, 'jump').length, 1, 'jump just after the ledge');

  const b = make(300, -120);
  let pressed = false;
  run(b, 0.6, (q) => {
    const go = !pressed && q.ball.vy > 0 && q.ball.y > -60;
    if (go) pressed = true;
    return press({ jump: true, jumpPressed: go });
  });
  assert.equal(seen(b, 'jump').length, 1, 'jump pressed just before landing');
});

test('walls stop the ball, from either side and at speed', () => {
  const w = run(make(200), 2, press({ left: true }));
  assert.ok(Math.abs(w.ball.x - (-60 + BALL.r)) < 1);
  const s = run(make(1300), 1, press({ right: true }));
  assert.ok(Math.abs(s.ball.x - (1420 - BALL.r)) < 1);
});

test('spikes, water and enemies kill; ball respawns at the checkpoint', () => {
  const w = make(3330);
  assert.equal(seen(w, 'checkpoint').length, 1);
  Object.assign(w.ball, { x: 4500, y: -60 });
  run(w, 0.5);
  assert.equal(seen(w, 'die')[0].cause, 'spikes');
  run(w, 1);
  assert.equal(w.state, 'play');
  assert.ok(Math.abs(w.ball.x - 3330) < 2);

  const g = run(make(2330), 1.2, press({ right: true }));
  assert.equal(seen(g, 'die')[0].cause, 'water');
  const e = make(2700);
  run(e, 1.5, press({ right: true }));
  assert.equal(seen(e, 'die')[0].cause, 'hit');
});

test('three deaths end the game', () => {
  const w = make();
  for (let i = 0; i < 3; i++) {
    Object.assign(w.ball, { x: 2420, y: 200 });
    run(w, 1.3);
  }
  assert.equal(w.state, 'over');
});

test('landing on an enemy squashes it and bounces the ball', () => {
  const w = make(300);
  Object.assign(w.ball, { x: w.enemies[1].x, y: -430 });
  run(w, 0.6);
  assert.equal(seen(w, 'stomp').length, 1);
  assert.equal(seen(w, 'die').length, 0);
});

test('crate slides into the notch, opens the gate for good, and is flush', () => {
  // Many approach positions: the crate must never skate over the notch.
  for (let dx = 0; dx < 40; dx++) {
    const w = make(7290 + dx * 0.37);
    run(w, 0.5, press({ right: true }));
    assert.ok(w.crates[0].x > 7360, 'crate moves');
    run(w, 4, press({ right: true }));
    assert.ok(w.crates[0].locked, `not seated, offset ${dx}: ${w.crates[0].x}`);
    assert.ok(w.gates[0].isOpen);
    assert.ok(w.ball.x > 7886, 'rolls straight over it');
  }
});

test('gate blocks the way until the crate is placed', () => {
  const w = run(make(7900), 2, press({ right: true }));
  assert.ok(w.ball.x < 8054);
});

test('crate cannot be pushed somewhere the player cannot get behind it', () => {
  const w = run(make(7470), 3, press({ left: true }));
  assert.ok(w.crates[0].x >= 7330 - 0.01);
});

test('moving platform carries the ball', () => {
  const w = make(5400);
  const m = w.movers[0];
  Object.assign(w.ball, { x: m.x + 80, y: m.y - 27, vx: 0 });
  run(w, 0.3);
  const offset = w.ball.x - m.x;
  run(w, 5);
  assert.ok(Math.abs(w.ball.x - m.x - offset) < 25, `drifted ${w.ball.x - m.x - offset}`);
  assert.ok(w.ball.grounded);
});

test('crumbling plank drops, then comes back', () => {
  const w = make(300);
  const c = w.crumbles[0];
  Object.assign(w.ball, { x: c.x + 50, y: c.y - 30 });
  run(w, 0.8);
  assert.equal(c.phase, 'gone');
  Object.assign(w.ball, { x: 300, y: -26, vx: 0, vy: 0 });
  run(w, 3);
  assert.equal(c.phase, 'idle');
});

test('every star is reachable with real inputs', () => {
  // Star 1: hop up the two planks.
  let w = make(2790);
  w.enemies[0].dead = true;
  run(w, 5, (q, t) => {
    const b = q.ball, y = b.y + b.r;
    const goal = y > -100 ? 2935 : 3150;
    const go = b.grounded && ((y > -100 && Math.abs(b.x - 2935) < 60) || (y < -100 && y > -200 && b.x > 2980));
    return press({ right: b.x < goal - 6, left: b.x > goal + 6, jump: b.vy < 0 || go, jumpPressed: go });
  });
  assert.ok(w.stars[0].got, `star 1: ball at ${w.ball.x},${w.ball.y}`);

  // Star 2: bounce on the mushroom and steer left.
  w = make(5140, -120);
  run(w, 1.8, (q) => press({ left: q.ball.x > 4850 && (q.ball.vy < 0 || q.ball.y < -250) }));
  assert.ok(w.stars[1].got, `star 2: ball at ${w.ball.x},${w.ball.y}`);

  // Star 3: stand on the crate, jump to the plank above.
  w = make(7290);
  run(w, 3, (q) => press({ right: q.crates[0].x < 7470 }));
  let phase = 0;
  run(w, 4, (q) => {
    const b = q.ball, c = q.crates[0];
    if (phase === 0 && b.grounded && b.x < c.x - 60) { phase = 1; return press({ right: true, jump: true, jumpPressed: true }); }
    if (phase === 0) return press({ left: true });
    const mid = c.x + 40;
    if (phase === 1 && b.grounded && b.y + b.r < -60 && Math.abs(b.vx) < 60) { phase = 2; return press({ jump: true, jumpPressed: true }); }
    const goal = phase === 1 ? mid : 7575;
    return press({ jump: true, right: b.x < goal - 12, left: b.x > goal + 12 });
  });
  assert.ok(w.stars[2].got, `star 3: phase ${phase} ball at ${w.ball.x},${w.ball.y}`);
});

test('coins float in open space, not inside the ground', () => {
  const w = new World(LEVELS[0]);
  for (const c of [...w.coins, ...w.stars, ...w.hearts]) {
    const h = w.terrain.heightAt(c.x);
    assert.ok(h === null || c.y < h - 15, `buried at ${c.x}`);
  }
});
