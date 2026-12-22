// The whole simulation. No DOM, canvas or audio: it reads an input object,
// advances by a fixed step and records events for the outside to react to.
import { BALL, CRATE, DEATH_TIME, LIVES, SPRING, STOMP } from './config.js';
import { Terrain, approach, circleRect, circleSegment, clamp } from './physics.js';

const BRIDGE_POINTS = 15;
const GROUND_NY = -0.55; // contact normals above this are walls, not floor

export class World {
  constructor(level) {
    this.level = level;
    this.terrain = new Terrain(level.islands, level.bottom);
    this.events = [];
    this.time = 0; // level clock: stops on death and at the goal
    this.clock = 0; // animation clock: always runs
    this.lives = LIVES;
    this.state = 'play'; // play | dead | won | over
    this.stateT = 0;
    this.goalX = level.goal.x;

    const list = (key, fn) => (level[key] || []).map(fn);
    this.rects = list('rects', (r) => ({ ...r }));
    this.gates = list('gates', (g) => ({ ...g, h0: g.h, open: 0, isOpen: false }));
    this.plates = list('plates', (p) => ({ ...p, down: 0, locked: false }));
    this.crates = list('crates', (c) => ({
      ...c, w: CRATE, h: CRATE, homeX: c.x, homeY: c.y, px: c.x, py: c.y, vy: 0, moving: 0, resting: true, locked: false,
    }));
    this.planks = list('planks', (p) => ({ ...p }));
    this.movers = list('movers', (m) => ({ ...m, homeX: m.x, homeY: m.y, px: m.x, py: m.y, vx: 0, vy: 0 }));
    this.crumbles = list('crumbles', (c) => ({ ...c, homeY: c.y, py: c.y, vy: 0, phase: 'idle', t: 0 }));
    this.bridges = list('bridges', (b) => ({
      ...b,
      off: new Float32Array(BRIDGE_POINTS),
      vel: new Float32Array(BRIDGE_POINTS),
      load: null,
    }));
    this.springs = list('springs', (s) => ({ ...s, t: 9, rect: { x: s.x - 46, y: s.y - 46, w: 92, h: 46 } }));
    this.spikes = list('spikes', (s) => ({ ...s, y: s.y ?? this.terrain.heightAt(s.x + 1) }));
    this.enemies = list('enemies', (e) => ({
      ...e, homeX: e.x, px: e.x, y: this.terrain.heightAt(e.x), py: this.terrain.heightAt(e.x), dir: -1, dead: false, t: 0,
    }));
    this.checkpoints = list('checkpoints', (c) => ({ ...c, y: this.terrain.heightAt(c.x), on: false, t: 0 }));
    this.coins = list('coins', ([x, y]) => ({ x, y, got: false }));
    this.stars = list('stars', ([x, y]) => ({ x, y, got: false }));
    this.hearts = list('hearts', ([x, y]) => ({ x, y, got: false }));
    this.coinCount = 0;

    this.spawn = { ...level.start };
    this.ball = {};
    this.#placeBall();
  }

  /** Water level at x: a raised pool if there is one, else the level's own. */
  waterAt(x) {
    const pool = this.level.pools?.find((p) => x > p.x0 && x < p.x1);
    return pool ? pool.y : this.level.water;
  }

  get starMask() {
    return this.stars.reduce((m, s, i) => m | (s.got ? 1 << i : 0), 0);
  }

  bridgeY(b, i) {
    const p = i / (BRIDGE_POINTS - 1);
    return b.y + 26 * 4 * p * (1 - p) + b.off[i];
  }

  emit(type, data = {}) {
    this.events.push({ type, ...data });
  }

  #placeBall() {
    const { x, y } = this.spawn;
    Object.assign(this.ball, {
      x, y, px: x, py: y, vx: 0, vy: 0, r: BALL.r,
      angle: 0, pAngle: 0, spin: 0, squash: 0, squashV: 0,
      grounded: false, ground: null, nx: 0, ny: -1,
      coyote: 0, buffer: 0, air: 0, jumping: false, pushing: 0, facing: 1, idle: 0,
    });
  }

  step(dt, input) {
    this.clock += dt;
    this.stateT += dt;
    this.holdingJump = input.jump;
    if (this.state === 'play') this.time += dt;

    this.#stepPlatforms(dt);
    if (this.state === 'dead') {
      if (this.stateT >= DEATH_TIME) this.#afterDeath();
    } else if (this.state !== 'over') {
      this.#stepBall(dt, this.state === 'won' ? this.#celebrate() : input);
    }
    this.#stepCrates(dt);
    this.#stepEnemies(dt);
    if (this.state === 'play') this.#triggers();
  }

  // ---- ball ---------------------------------------------------------------

  #celebrate() {
    // Roll to a stop just past the flag, then hop happily.
    const b = this.ball;
    const hop = this.stateT > 0.5 && this.stateT < 2.6 && b.grounded;
    return { left: false, right: b.x < this.goalX + 50, jump: true, jumpPressed: hop, small: true };
  }

  #stepBall(dt, input) {
    const b = this.ball;
    b.px = b.x;
    b.py = b.y;
    b.pAngle = b.angle;

    const dir = (input.right ? 1 : 0) - (input.left ? 1 : 0);
    if (dir) b.facing = dir;
    b.idle = dir || !b.grounded ? 0 : b.idle + dt;

    if (b.grounded) this.#rollOnGround(b, dir, dt);
    else {
      const top = BALL.maxSpeed;
      if (dir && b.vx * dir < top) b.vx = dir * Math.min(top, b.vx * dir + BALL.airAccel * dt);
      else b.vx = approach(b.vx, dir * top, BALL.airBrake * dt);
    }

    // Jump: buffered presses, coyote time and variable height.
    b.buffer = input.jumpPressed ? BALL.buffer : b.buffer - dt;
    b.coyote = b.grounded ? BALL.coyote : b.coyote - dt;
    if (b.buffer > 0 && b.coyote > 0) {
      b.vy = -(input.small ? BALL.jump * 0.55 : BALL.jump);
      b.buffer = b.coyote = 0;
      b.jumping = true;
      b.grounded = false;
      b.ground = null;
      b.squashV = 5;
      this.emit('jump', { x: b.x, y: b.y + b.r });
    }
    if (b.jumping && !input.jump && b.vy < 0) {
      b.vy *= BALL.jumpCut;
      b.jumping = false;
    }
    if (b.vy >= 0) b.jumping = false;

    b.vy = Math.min(BALL.maxFall, b.vy + BALL.gravity * (b.vy > 0 ? BALL.fallGravity : 1) * dt);
    // Landing on a slope turns falling speed into rolling speed: keep it in hand.
    b.vx = clamp(b.vx, -BALL.topSpeed, BALL.topSpeed);
    b.x += b.vx * dt;
    b.y += b.vy * dt;

    this.#collideBall(b, dt);

    // Rolling without slipping on the ground; keeps spinning in the air.
    if (b.grounded) {
      const surface = b.ground?.vx ?? 0;
      b.spin = ((b.vx - surface) * -b.ny + b.vy * b.nx) / b.r;
      if (b.idle > 0.35) {
        // Resting: turn the face gently back upright.
        const off = Math.atan2(Math.sin(b.angle), Math.cos(b.angle));
        b.spin = -off * 5;
      }
    } else b.spin *= 1 - 0.5 * dt;
    b.angle += b.spin * dt;

    // Squash and stretch: a damped spring.
    b.squashV += (-b.squash * 420 - b.squashV * 20) * dt;
    b.squash = clamp(b.squash + b.squashV * dt, -0.3, 0.3);
  }

  #rollOnGround(b, dir, dt) {
    const tx = -b.ny, ty = b.nx; // tangent, pointing right
    const surface = (b.ground?.vx ?? 0) * tx;
    const v = b.vx * tx + b.vy * ty - surface;
    const target = dir * BALL.maxSpeed;
    let rate = BALL.brake;
    if (dir) {
      if (v * dir < 0) rate = BALL.turnAccel;
      else if (v * dir > BALL.maxSpeed) rate = BALL.overspeedDrag;
      else rate = BALL.accel;
    }
    // Contact resolution keeps all of gravity's pull along the slope. Give most
    // of it back, or all of it at rest, so the ball never creeps downhill.
    const resting = !dir && Math.abs(v) < 40;
    const pull = BALL.gravity * ty * (resting ? 1 : 1 - BALL.slopeGravity) * dt;
    const dv = approach(v, target, rate * dt) - v - pull;
    b.vx += dv * tx;
    b.vy += dv * ty;
  }

  #collideBall(b, dt) {
    const wasAir = b.air;
    let ground = null, gnx = 0, gny = -1, impact = 0;
    b.pushing = Math.max(0, b.pushing - dt);

    const resolve = (c, body) => {
      b.x += c.nx * c.pen;
      b.y += c.ny * c.pen;
      const bvx = body?.vx ?? 0, bvy = body?.vy ?? 0;
      const vn = (b.vx - bvx) * c.nx + (b.vy - bvy) * c.ny;
      const floor = c.ny < GROUND_NY;
      if (vn < 0) {
        const e = floor && -vn > BALL.bounceMin ? BALL.bounce : 0;
        b.vx -= (1 + e) * vn * c.nx;
        b.vy -= (1 + e) * vn * c.ny;
        if (floor) impact = Math.max(impact, -vn);
      }
      if (floor && (!ground || c.ny < gny)) {
        ground = body || this.terrain;
        gnx = c.nx;
        gny = c.ny;
      }
    };

    for (let i = 0; i < 3; i++) {
      let hit = false;
      const solid = (c, body) => {
        if (c) {
          hit = true;
          resolve(c, body);
        }
      };
      this.terrain.each(b.x - b.r, b.x + b.r, (s) =>
        solid(circleSegment(b.x, b.y, b.r, s.ax, s.ay, s.bx, s.by)));
      for (const r of this.rects) solid(circleRect(b.x, b.y, b.r, r));
      for (const g of this.gates) if (g.h > 1) solid(circleRect(b.x, b.y, b.r, g));
      for (const c of this.crates) this.#touchCrate(b, c, solid);
      for (const s of this.springs) this.#touchSpring(b, s, solid);
      for (const p of this.planks) solid(this.#onTop(b, p, p.x, p.y, p.x + p.w, p.y), null);
      for (const m of this.movers) solid(this.#onTop(b, m, m.x, m.y, m.x + m.w, m.y), m);
      for (const c of this.crumbles) {
        if (c.phase === 'gone') continue;
        const hitC = this.#onTop(b, c, c.x, c.y, c.x + c.w, c.y);
        if (hitC && c.phase === 'idle') {
          c.phase = 'shake';
          c.t = 0;
          this.emit('crumble', { x: c.x + c.w / 2, y: c.y });
        }
        solid(hitC, null);
      }
      for (const br of this.bridges) this.#touchBridge(b, br, solid);
      if (!hit) break;
    }

    b.grounded = !!ground;
    b.ground = ground;
    if (ground) {
      b.nx = gnx;
      b.ny = gny;
      b.air = 0;
      if (wasAir > 0.1 && impact > 200) {
        b.squashV = -Math.min(8, impact / 110);
        this.emit('land', { x: b.x, y: b.y + b.r, impact });
      }
    } else b.air += dt;
  }

  /** One-way surfaces: solid only when arriving from above. */
  #onTop(b, body, x0, y0, x1, y1) {
    if (b.x < x0 - b.r || b.x > x1 + b.r) return null;
    if (b.vy < (body?.vy ?? 0) - 1) return null;
    const c = circleSegment(b.x, b.y, b.r, x0, y0, x1, y1);
    return c && c.ny < GROUND_NY && c.pen < 13 ? c : null;
  }

  #touchBridge(b, br, solid) {
    if (b.x < br.x0 - b.r || b.x > br.x1 + b.r) return;
    const step = (br.x1 - br.x0) / (BRIDGE_POINTS - 1);
    const i0 = clamp(Math.floor((b.x - b.r - br.x0) / step), 0, BRIDGE_POINTS - 2);
    const i1 = clamp(Math.floor((b.x + b.r - br.x0) / step), 0, BRIDGE_POINTS - 2);
    for (let i = i0; i <= i1; i++) {
      const x = br.x0 + i * step;
      const c = this.#onTop(b, null, x, this.bridgeY(br, i), x + step, this.bridgeY(br, i + 1));
      if (c) {
        br.load = b.x;
        solid(c, null);
      }
    }
  }

  #touchSpring(b, s, solid) {
    const c = circleRect(b.x, b.y, b.r, s.rect);
    if (!c) return;
    if (c.ny < -0.4 && b.vy >= 0) {
      b.y += c.ny * c.pen;
      b.vy = -SPRING;
      b.jumping = false;
      b.coyote = 0;
      b.squashV = 7;
      s.t = 0;
      this.emit('spring', { x: s.x, y: s.y - 46 });
    } else solid(c, null);
  }

  #touchCrate(b, c, solid) {
    const hit = circleRect(b.x, b.y, b.r, c);
    if (!hit) return;
    if (!c.locked && Math.abs(hit.nx) > 0.9) {
      const dir = -Math.sign(hit.nx);
      if (b.vx * dir > 0) {
        const moved = this.#moveCrate(c, dir * hit.pen);
        hit.pen -= Math.abs(moved);
        if (moved) {
          c.moving = 0.08;
          b.pushing = 0.1;
          if (b.vx * dir > BALL.pushSpeed) b.vx = dir * BALL.pushSpeed;
          if (hit.pen <= 0.001) return;
        }
      }
    }
    solid(hit, null);
  }

  // ---- crates -------------------------------------------------------------

  /** Highest surface under a crate-wide span, ignoring anything above its top. */
  #crateFloor(c, x) {
    let y = Infinity;
    for (let sx = x + 1; sx < x + c.w; sx += 7) {
      const h = this.terrain.heightAt(Math.min(sx, x + c.w - 1));
      if (h !== null) y = Math.min(y, h);
    }
    for (const o of this.crates) {
      if (o !== c && x + c.w > o.x && x < o.x + o.w && o.y > c.y) y = Math.min(y, o.y);
    }
    return y;
  }

  #moveCrate(c, dx) {
    const x = c.x + dx;
    if (c.minX !== undefined && x < c.minX) return 0;
    // A resting crate may climb tiny bumps. One that has begun to drop may not,
    // or it would skate across the notch instead of falling in.
    if (this.#crateFloor(c, x) < c.y + c.h - (c.resting ? 6 : 0)) return 0;
    const blocks = (r) => x + c.w > r.x && x < r.x + r.w && c.y + c.h > r.y + 1 && c.y < r.y + r.h - 1;
    if (this.rects.some(blocks) || this.gates.some((g) => g.h > 1 && blocks(g))) return 0;
    if (this.crates.some((o) => o !== c && blocks(o))) return 0;
    c.x = x;
    return dx;
  }

  #stepCrates(dt) {
    for (const c of this.crates) {
      c.px = c.xPrev ?? c.x;
      c.py = c.y;
      c.xPrev = c.x;
      c.moving = Math.max(0, c.moving - dt);
      if (c.locked) continue;
      const floor = this.#crateFloor(c, c.x) - c.h;
      c.vy += BALL.gravity * dt;
      c.y += c.vy * dt;
      c.resting = c.y >= floor;
      if (c.resting) {
        if (c.vy > 150) this.emit('thud', { x: c.x + c.w / 2, y: floor + c.h });
        c.y = floor;
        c.vy = 0;
        for (const p of this.plates) {
          if (Math.abs(p.y - (c.y + c.h)) < 3 && c.x >= p.x - 2 && c.x + c.w <= p.x + p.w + 2) {
            c.locked = true;
            p.locked = true;
          }
        }
      }
      if (c.y > this.level.water + 200) {
        this.emit('splash', { x: c.x, y: this.waterAt(c.x) });
        Object.assign(c, { x: c.homeX, y: c.homeY, px: c.homeX, py: c.homeY, xPrev: c.homeX, vy: 0 });
      }
    }
  }

  // ---- platforms and mechanisms --------------------------------------------

  #stepPlatforms(dt) {
    for (const m of this.movers) {
      m.px = m.x;
      m.py = m.y;
      const t = (1 - Math.cos((this.clock * Math.PI) / m.time)) / 2;
      m.x = m.homeX + (m.toX - m.homeX) * t;
      m.y = m.homeY + (m.toY - m.homeY) * t;
      m.vx = (m.x - m.px) / dt;
      m.vy = (m.y - m.py) / dt;
    }
    for (const c of this.crumbles) {
      c.py = c.y;
      c.t += dt;
      if (c.phase === 'shake' && c.t > 0.7) {
        c.phase = 'gone';
        c.t = 0;
        this.emit('crumbled', { x: c.x + c.w / 2, y: c.y });
      } else if (c.phase === 'gone') {
        c.vy += 1800 * dt;
        c.y += c.vy * dt;
        if (c.t > 2.4) Object.assign(c, { phase: 'idle', y: c.homeY, py: c.homeY, vy: 0, t: 0 });
      }
    }
    for (const br of this.bridges) {
      const u = br.load === null ? 0 : clamp((br.load - br.x0) / (br.x1 - br.x0), 0.02, 0.98);
      const depth = br.load === null ? 0 : 34 * 4 * u * (1 - u);
      for (let i = 1; i < BRIDGE_POINTS - 1; i++) {
        const p = i / (BRIDGE_POINTS - 1);
        const goal = depth * (p < u ? p / u : (1 - p) / (1 - u));
        br.vel[i] += ((goal - br.off[i]) * 170 - br.vel[i] * 11) * dt;
        br.off[i] += br.vel[i] * dt;
      }
      br.load = null;
    }
    for (const s of this.springs) s.t += dt;
    const b = this.ball;
    for (const p of this.plates) {
      const pressed = p.locked ||
        (b.grounded && b.x > p.x && b.x < p.x + p.w && Math.abs(b.y + b.r - p.y) < 6);
      if (pressed && !p.pressed) this.emit('click', { x: p.x + p.w / 2, y: p.y });
      p.pressed = pressed;
      p.down = approach(p.down, pressed ? 1 : 0, dt * 9);
      for (const g of this.gates) {
        if (g.id !== p.opens) continue;
        if (pressed && !g.isOpen) this.emit('gate', { x: g.x + g.w / 2, y: g.y + g.h0 });
        g.isOpen = pressed;
        g.open = approach(g.open, pressed ? 1 : 0, dt * 1.3);
        g.h = g.h0 * (1 - g.open);
      }
    }
  }

  #stepEnemies(dt) {
    for (const e of this.enemies) {
      e.px = e.x;
      e.py = e.y;
      e.t += dt;
      if (e.dead) continue;
      e.x += e.dir * e.speed * dt;
      if (e.x < e.min) e.dir = 1;
      if (e.x > e.max) e.dir = -1;
      e.y = this.terrain.heightAt(e.x) ?? e.y;
    }
  }

  // ---- things the ball touches ----------------------------------------------

  #triggers() {
    const b = this.ball;
    const near = (o, d) => (b.x - o.x) ** 2 + (b.y - o.y) ** 2 < d * d;

    for (const c of this.coins) {
      if (!c.got && near(c, b.r + 20)) {
        c.got = true;
        this.coinCount++;
        this.emit('coin', { x: c.x, y: c.y });
      }
    }
    for (const s of this.stars) {
      if (!s.got && near(s, b.r + 26)) {
        s.got = true;
        this.emit('star', { x: s.x, y: s.y });
      }
    }
    for (const h of this.hearts) {
      if (!h.got && near(h, b.r + 24)) {
        h.got = true;
        this.lives++;
        this.emit('heart', { x: h.x, y: h.y });
      }
    }
    for (const c of this.checkpoints) {
      if (!c.on && Math.abs(b.x - c.x) < 34 && Math.abs(b.y - c.y) < 230) {
        c.on = true;
        c.t = this.clock;
        this.spawn = { x: c.x, y: c.y - b.r };
        this.emit('checkpoint', { x: c.x, y: c.y - 90 });
      }
    }

    for (const e of this.enemies) {
      if (e.dead) continue;
      const c = circleRect(b.x, b.y, b.r - 3, { x: e.x - 25, y: e.y - 48, w: 50, h: 48 });
      if (!c) continue;
      if (b.vy > 40 && b.y < e.y - 44) {
        e.dead = true;
        e.t = 0;
        b.vy = -(this.holdingJump ? STOMP.held : STOMP.bounce);
        b.jumping = false;
        b.grounded = false;
        b.squashV = 5;
        this.emit('stomp', { x: e.x, y: e.y - 24 });
      } else return this.#die('hit');
    }
    for (const s of this.spikes) {
      if (circleRect(b.x, b.y, b.r - 4, { x: s.x + 8, y: s.y - 24, w: s.w - 16, h: 24 })) return this.#die('spikes');
    }
    if (b.y > this.waterAt(b.x) + 12) return this.#die('water');

    if (b.x > this.goalX - 10) {
      this.state = 'won';
      this.stateT = 0;
      this.emit('win', { x: this.goalX, y: b.y });
    }
  }

  #die(cause) {
    this.lives--;
    this.state = 'dead';
    this.stateT = 0;
    this.emit('die', { x: this.ball.x, y: this.ball.y, cause });
  }

  #afterDeath() {
    if (this.lives <= 0) {
      this.state = 'over';
      this.emit('gameover');
      return;
    }
    this.#placeBall();
    this.state = 'play';
    this.stateT = 0;
    for (const e of this.enemies) if (!e.dead) Object.assign(e, { x: e.homeX, px: e.homeX, dir: -1 });
    for (const c of this.crumbles) Object.assign(c, { phase: 'idle', y: c.homeY, py: c.homeY, vy: 0, t: 0 });
    this.emit('respawn', { x: this.ball.x, y: this.ball.y });
  }
}
