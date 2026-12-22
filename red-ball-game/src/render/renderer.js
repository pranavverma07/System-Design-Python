import { DEATH_TIME } from '../config.js';
import { clamp, lerp } from '../physics.js';
import { Background } from './background.js';
import { TerrainPainter } from './terrain.js';
import * as S from './sprites.js';
import { TAU, circle, gradient } from './util.js';

const MAX_DPR = 2;
const BRIDGE_POINTS = 15;

export class Renderer {
  constructor(canvas) {
    this.canvas = canvas;
    this.ctx = canvas.getContext('2d', { alpha: false });
    this.background = new Background();
    this.quality = 1; // lowered automatically on slow phones
    this.slow = 0;
    this.trail = [];
  }

  setWorld(world) {
    this.world = world;
    this.trail.length = 0;
    this.ground = new TerrainPainter(world);
    if (this.scale) this.ground.resize(this.scale);
    this.trees = world.level.trees.map(([x, kind, s]) => ({ x, kind, s, y: world.terrain.heightAt(x) ?? 0 }));
    this.signs = world.level.signs.map((s) => ({ ...s, y: world.terrain.heightAt(s.x) }));
    this.goalY = world.terrain.heightAt(world.goalX);
  }

  resize(cssW, cssH, camera) {
    const dpr = Math.min(window.devicePixelRatio || 1, MAX_DPR) * this.quality;
    this.canvas.width = Math.round(cssW * dpr);
    this.canvas.height = Math.round(cssH * dpr);
    this.scale = camera.scale * dpr;
    this.background.resize(this.scale, this.canvas.width, this.canvas.height);
    S.clearTrees();
    this.ground?.resize(this.scale);
  }

  /** Watches real frame times; returns true when resolution should drop a step. */
  tooSlow(frameMs) {
    this.slow = clamp(this.slow + (frameMs > 24 && frameMs < 200 ? 1 : -0.6), 0, 90);
    if (this.slow < 90 || this.quality < 0.6) return false;
    this.slow = 0;
    this.quality *= 0.8;
    return true;
  }

  /**
   * alpha blends the last two physics steps. `shot` optionally frames a
   * different view: {x, y, zoom} for the title screen.
   */
  draw(camera, particles, alpha, shot) {
    const { ctx, world: w, canvas } = this;
    const s = this.scale * (shot?.zoom ?? 1);
    const vw = canvas.width / s, vh = canvas.height / s;
    let cx = shot ? shot.x : lerp(camera.px, camera.x, alpha);
    let cy = shot ? shot.y : lerp(camera.py, camera.y, alpha);
    if (camera.shake > 0) {
      const k = camera.shake * camera.shake * 16;
      cx += Math.sin(w.clock * 71) * k;
      cy += Math.cos(w.clock * 83) * k;
    }
    const t = w.clock;

    ctx.setTransform(s, 0, 0, s, canvas.width / 2, canvas.height / 2);
    this.background.draw(ctx, cx, cy, vw, vh, t);

    // Snap to whole pixels so cached ground chunks never show seams.
    ctx.setTransform(s, 0, 0, s, Math.round(canvas.width / 2 - cx * s), Math.round(canvas.height / 2 - cy * s));
    const left = cx - vw / 2, right = cx + vw / 2, top = cy - vh / 2, bottom = cy + vh / 2;
    const seen = (x, pad = 80) => x > left - pad && x < right + pad;

    for (const tr of this.trees) {
      if (seen(tr.x, 200)) S.drawTree(ctx, S.treeSprite(tr.kind, this.scale), tr.x, tr.y, tr.s, t);
    }
    this.#water(ctx, left, right, w.level.water, bottom, t);
    for (const p of w.level.pools || []) {
      if (p.x1 > left && p.x0 < right) this.#water(ctx, Math.max(left, p.x0), Math.min(right, p.x1), p.y, bottom, t);
    }
    for (const sg of this.signs) if (seen(sg.x)) S.drawSign(ctx, sg.x, sg.y, sg.icon);
    for (const p of w.plates) if (seen(p.x, 120)) S.drawPlate(ctx, p);
    this.ground.draw(ctx, left, right, top, bottom);
    for (const p of w.plates) if (seen(p.x, 120)) S.drawPlate(ctx, p);

    for (const g of w.gates) if (seen(g.x, 120)) S.drawGate(ctx, g);
    if (seen(w.goalX, 150)) S.drawGoal(ctx, w.goalX, this.goalY, t, w.state === 'won' ? w.stateT : -1);
    for (const c of w.checkpoints) if (seen(c.x)) S.drawCheckpoint(ctx, c, t);
    for (const p of w.spikes) if (seen(p.x + p.w / 2, 150)) S.drawSpikes(ctx, p);
    for (const p of w.planks) if (seen(p.x + p.w / 2, 150)) S.drawPlank(ctx, p.x, p.y, p.w);
    for (const m of w.movers) {
      if (!seen((m.homeX + m.toX) / 2, 500)) continue;
      S.drawRail(ctx, m);
      S.drawPlank(ctx, lerp(m.px, m.x, alpha), lerp(m.py, m.y, alpha), m.w, 'mover');
    }
    for (const c of w.crumbles) if (seen(c.x, 200)) S.drawCrumble(ctx, c, lerp(c.py, c.y, alpha));
    for (const b of w.bridges) if (b.x1 > left - 40 && b.x0 < right + 40) S.drawBridge(ctx, b, (i) => w.bridgeY(b, i), BRIDGE_POINTS);
    for (const c of w.crates) {
      if (!seen(c.x, 120)) continue;
      if (c.minX !== undefined) S.drawStake(ctx, c.minX - 6, w.terrain.heightAt(c.minX - 6));
      S.drawCrate(ctx, lerp(c.px, c.x, alpha), lerp(c.py, c.y, alpha), c.w);
    }
    for (const q of w.springs) if (seen(q.x)) S.drawSpring(ctx, q);

    for (const c of w.coins) if (!c.got && seen(c.x, 30)) S.drawCoin(ctx, c.x, c.y, t);
    for (const c of w.hearts) if (!c.got && seen(c.x, 40)) S.drawHeart(ctx, c.x, c.y, t);
    for (const c of w.stars) if (!c.got && seen(c.x, 60)) S.drawStar(ctx, c.x, c.y, t);
    for (const e of w.enemies) {
      if (!seen(e.x)) continue;
      const ex = lerp(e.px, e.x, alpha), ey = lerp(e.py, e.y, alpha);
      if (!e.dead) S.drawShadow(ctx, ex, ey, 27, 0.28);
      S.drawEnemy(ctx, e, ex, ey);
    }

    if (w.state !== 'dead' && w.state !== 'over' && !shot?.hideBall) this.#ball(ctx, w, alpha, t);
    particles.draw(ctx);

    // Butterflies wander along with the view.
    for (let i = 0; i < 3; i++) {
      const home = Math.floor(cx / 900) * 900 + i * 420 + 100;
      const bx = home + Math.sin(t * 0.4 + i * 2) * 90, by = (w.terrain.heightAt(home) ?? 0) - 120 - i * 26 + Math.sin(t * 1.3 + i) * 26;
      if (seen(bx, 20)) S.drawButterfly(ctx, bx, by, t + i, ['#fff', '#ffd23f', '#ff9ecb'][i]);
    }

    this.#iris(ctx, w, cx, cy, s, alpha);
  }

  #ball(ctx, w, alpha, t) {
    const b = w.ball;
    const x = lerp(b.px, b.x, alpha), y = lerp(b.py, b.y, alpha);
    const h = w.terrain.heightAt(x);
    if (h !== null && h > y) {
      const d = h - y - b.r;
      if (d < 260) S.drawShadow(ctx, x, h, 25 * (1 - d / 420), 0.32 * (1 - d / 260));
    }
    // A soft streak at high speed.
    const fast = Math.hypot(b.vx, b.vy) > 520;
    this.trail.push([x, y, fast ? 1 : 0]);
    if (this.trail.length > 9) this.trail.shift();
    ctx.fillStyle = '#ff6a50';
    this.trail.forEach(([tx, ty, on], i) => {
      if (!on || i > 7 || Math.abs(tx - x) + Math.abs(ty - y) > 300) return;
      ctx.globalAlpha = i * 0.025;
      circle(ctx, tx, ty, b.r * (0.4 + i * 0.07));
      ctx.fill();
    });
    ctx.globalAlpha = 1;

    let mood = 'normal';
    if (w.state === 'won') mood = 'happy';
    else if (!b.grounded && b.vy > 620) mood = 'scared';
    else if (!b.grounded && b.air > 0.05) mood = 'jump';
    S.drawBall(ctx, {
      x, y, r: b.r, mood, squash: b.squash,
      angle: lerp(b.pAngle, b.angle, alpha),
      look: b.idle > 1.6 ? Math.sin(t * 1.4) : b.facing,
      lookY: clamp(b.vy / 500, -1, 1),
      blink: t % 3.1 < 0.12,
    });
  }

  #water(ctx, left, right, y, bottom, t) {
    if (bottom < y - 20) return;
    const band = (dy, amp, sp, fill) => {
      ctx.fillStyle = fill;
      ctx.beginPath();
      ctx.moveTo(left - 22, bottom + 5);
      const from = Math.floor(left / 22) * 22; // fixed grid, so waves do not swim with the camera
      for (let x = from; x <= right + 22; x += 22) ctx.lineTo(x, y + dy + Math.sin(x * 0.019 + t * sp) * amp + Math.sin(x * 0.043 - t * 1.3) * amp * 0.4);
      ctx.lineTo(right + 22, bottom + 5);
      ctx.fill();
    };
    band(-8, 6, 1.5, 'rgba(190,247,250,.75)');
    band(0, 6, 1.5, gradient(ctx, 0, y, 0, y + 260, '#3cc3dd', '#1f86bd', '#17599b'));
    band(22, 7, -1.1, 'rgba(120,230,240,.22)');
  }

  /** Circle wipe that closes on the ball when it dies and opens on respawn. */
  #iris(ctx, w, cx, cy, s, alpha) {
    let k = 1;
    if (w.state === 'dead') k = 1 - clamp((w.stateT - 0.45) / (DEATH_TIME - 0.5), 0, 1);
    else if (w.state === 'play' && w.stateT < 0.45) k = w.stateT / 0.45;
    if (k >= 1) return;
    const { width, height } = this.canvas;
    const x = width / 2 + (w.ball.x - cx) * s, y = height / 2 + (Math.min(w.ball.y, w.waterAt(w.ball.x)) - cy) * s;
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.fillStyle = '#3a1530';
    ctx.beginPath();
    ctx.rect(0, 0, width, height);
    ctx.arc(x, y, Math.max(0, k * k * Math.hypot(width, height)), 0, TAU, true);
    ctx.fill();
  }
}
