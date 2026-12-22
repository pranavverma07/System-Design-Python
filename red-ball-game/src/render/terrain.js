// Paints the ground and fixed scenery into cached chunks, so each frame only
// copies a few images however detailed the ground is.
import { circle, ellipse, gradient, makeCanvas, roundRect, seeded } from './util.js';

const TOP = -800, BOTTOM = 700, CHUNK = 512;
const DEEP = '#4a2540';

export class TerrainPainter {
  constructor(world) {
    this.world = world;
    this.chunks = new Map();
    this.islands = world.terrain.islands.map((isl, i) => this.#prepare(isl, i));
  }

  resize(scale) {
    this.scale = scale;
    this.px = Math.round(CHUNK * scale);
    this.size = this.px / scale;
    this.chunks.clear();
  }

  #prepare({ top, x0, x1 }, index) {
    const body = new Path2D();
    body.moveTo(x0, BOTTOM);
    for (const [x, y] of top) body.lineTo(x, y);
    body.lineTo(x1, BOTTOM);
    body.closePath();

    // Grass runs along each stretch between vertical walls.
    const notches = this.world.level.notches || [];
    const bare = (x) => notches.some(([a, b]) => x > a && x < b);
    const runs = [];
    let run = [top[0]];
    for (let i = 1; i < top.length; i++) {
      if (top[i][0] === top[i - 1][0]) {
        runs.push(run);
        run = [];
      }
      run.push(top[i]);
    }
    runs.push(run);
    const grass = runs
      .filter((r) => r.length > 1 && !bare((r[0][0] + r.at(-1)[0]) / 2))
      .map((r) => resample(r, 13));

    const rand = seeded(index * 97 + 3);
    const stones = [];
    for (let x = x0 + 30; x < x1 - 20; x += 34 + rand() * 60) {
      const h = this.world.terrain.heightAt(x);
      stones.push({ x, y: h + 62 + rand() * 330, r: 8 + rand() * 20, a: rand() * 3, k: rand() });
    }
    const flowers = [];
    for (const g of grass) {
      for (let i = 3; i < g.length - 3; i += 2 + ((rand() * 7) | 0)) flowers.push({ x: g[i][0], y: g[i][1], k: rand(), s: 0.8 + rand() * 0.5 });
    }
    return { body, grass, stones, flowers, x0, x1 };
  }

  draw(ctx, left, right, top, bottom) {
    const a = Math.floor(left / this.size), b = Math.floor(right / this.size);
    for (let i = a; i <= b; i++) this.#blit(ctx, this.#chunk(i), i, top, bottom);
    // Paint the next chunk ahead of time; keep only what is near.
    if (!this.chunks.has(b + 1)) this.#chunk(b + 1);
    for (const key of this.chunks.keys()) if (key < a - 2 || key > b + 2) this.chunks.delete(key);
    if (bottom > BOTTOM) {
      ctx.fillStyle = DEEP;
      for (const isl of this.islands) {
        if (isl.x1 > left && isl.x0 < right) ctx.fillRect(isl.x0, BOTTOM - 1, isl.x1 - isl.x0, bottom - BOTTOM + 1);
      }
    }
  }

  #blit(ctx, img, i, top, bottom) {
    const s = this.scale;
    const y0 = Math.max(0, Math.floor((top - TOP) * s)), y1 = Math.min(img.height, Math.ceil((bottom - TOP) * s));
    if (y1 > y0) ctx.drawImage(img, 0, y0, img.width, y1 - y0, i * this.size, TOP + y0 / s, this.size, (y1 - y0) / s);
  }

  #chunk(i) {
    let img = this.chunks.get(i);
    if (img) return img;
    img = makeCanvas(this.px, (BOTTOM - TOP) * this.scale);
    this.chunks.set(i, img);
    const c = img.getContext('2d');
    const x0 = i * this.size, x1 = x0 + this.size;
    c.scale(this.scale, this.scale);
    c.translate(-x0, -TOP);
    for (const r of this.world.rects) if (r.look === 'tower' && r.x < x1 + 60 && r.x + r.w > x0 - 60) paintTower(c, r);
    for (const isl of this.islands) if (isl.x1 > x0 - 60 && isl.x0 < x1 + 60) this.#paint(c, isl, x0, x1);
    for (const n of this.world.level.notches || []) if (n[0] < x1 + 20 && n[1] > x0 - 20) paintNotch(c, n);
    return img;
  }

  #paint(c, isl, x0, x1) {
    c.save();
    c.clip(isl.body);
    c.fillStyle = gradient(c, 0, -300, 0, BOTTOM, '#d98a4e', '#c06f43', '#96493f', '#6b3340', DEEP);
    c.fillRect(x0, TOP, x1 - x0, BOTTOM - TOP);

    // Wavy layers of earth.
    c.lineCap = 'round';
    for (let k = 0; k < 5; k++) {
      c.strokeStyle = k % 2 ? 'rgba(70,25,45,.13)' : 'rgba(255,205,130,.13)';
      c.lineWidth = 26 + k * 7;
      c.beginPath();
      for (let x = x0 - 40; x <= x1 + 40; x += 20) c.lineTo(x, -170 + k * 128 + Math.sin(x / 170 + k * 2) * 22 + Math.sin(x / 61 + k) * 7);
      c.stroke();
    }
    for (const s of isl.stones) {
      if (s.x < x0 - 40 || s.x > x1 + 40) continue;
      if (s.k < 0.16) { fossil(c, s); continue; }
      c.fillStyle = 'rgba(60,20,40,.28)';
      ellipse(c, s.x, s.y + 4, s.r, s.r * 0.72, s.a * 0.2); c.fill();
      c.fillStyle = s.k > 0.6 ? '#e2a263' : '#a95c48';
      ellipse(c, s.x, s.y, s.r, s.r * 0.7, s.a * 0.2); c.fill();
      c.fillStyle = 'rgba(255,235,190,.35)';
      ellipse(c, s.x - s.r * 0.25, s.y - s.r * 0.25, s.r * 0.45, s.r * 0.22, s.a * 0.2); c.fill();
    }
    // Shade just inside every edge gives the ground thickness.
    c.strokeStyle = 'rgba(75,25,45,.3)';
    c.lineWidth = 22;
    c.stroke(isl.body);
    c.strokeStyle = 'rgba(255,200,130,.35)';
    c.lineWidth = 7;
    c.stroke(isl.body);
    c.restore();

    for (const g of isl.grass) if (g.at(-1)[0] > x0 - 40 && g[0][0] < x1 + 40) paintGrass(c, g, x0, x1);
    for (const f of isl.flowers) if (f.x > x0 - 30 && f.x < x1 + 30) paintFlower(c, f);
  }
}

function resample(run, step) {
  const out = [];
  let i = 0;
  const x0 = run[0][0], x1 = run.at(-1)[0];
  const n = Math.max(2, Math.round((x1 - x0) / step));
  for (let k = 0; k <= n; k++) {
    const x = x0 + ((x1 - x0) * k) / n;
    while (i < run.length - 2 && run[i + 1][0] < x) i++;
    const [ax, ay] = run[i], [bx, by] = run[i + 1];
    out.push([x, ay + ((by - ay) * (x - ax)) / (bx - ax || 1)]);
  }
  return out;
}

function paintGrass(c, pts, x0, x1) {
  const near = pts.filter(([x]) => x > x0 - 60 && x < x1 + 60);
  if (near.length < 2) return;
  const line = (dy) => {
    c.beginPath();
    for (const [x, y] of near) c.lineTo(x, y + dy);
  };
  const first = pts[0][0];
  const id = (x) => Math.round((x - first) / 13);
  // Drips of turf hanging over the soil, then the turf itself.
  for (const [dy, color, k] of [[5, 'rgba(70,30,45,.3)', 1], [0, '#3f9a35', 1], [-5, '#5dbb37', 0.82]]) {
    c.fillStyle = color;
    c.beginPath();
    for (const [x, y] of near) {
      const n = id(x), len = (13 + ((n * 7919) % 13)) * k;
      c.moveTo(x - 9, y);
      c.lineTo(x - 9, y + 6 + dy);
      c.quadraticCurveTo(x - 8, y + len + 8 + dy, x, y + len + 9 + dy);
      c.quadraticCurveTo(x + 8, y + len + 8 + dy, x + 9, y + 6 + dy);
      c.lineTo(x + 9, y);
    }
    c.fill();
  }
  c.lineCap = c.lineJoin = 'round';
  c.strokeStyle = '#7fd63a'; c.lineWidth = 13; line(6); c.stroke();
  c.strokeStyle = '#b6f05a'; c.lineWidth = 5; line(2.5); c.stroke();
  // Little blades poking up.
  c.strokeStyle = '#6cc936';
  c.lineWidth = 3.4;
  c.beginPath();
  for (const [x, y] of near) {
    const n = id(x);
    if ((n * 31) % 5 < 2) {
      const h = 7 + ((n * 17) % 9);
      c.moveTo(x, y + 4); c.quadraticCurveTo(x, y - h * 0.5, x + 4, y - h);
      c.moveTo(x + 5, y + 4); c.quadraticCurveTo(x + 6, y - h * 0.4, x + 11, y - h * 0.7);
    }
  }
  c.stroke();
}

const PETALS = ['#ffffff', '#ffd23f', '#ff8fc0', '#b79bff'];
function paintFlower(c, { x, y, k, s }) {
  if (k < 0.3) {
    // Fern
    c.strokeStyle = '#4fae37'; c.lineWidth = 4 * s; c.lineCap = 'round';
    c.beginPath();
    for (const d of [-1, -0.5, 0.1, 0.6, 1.1]) {
      c.moveTo(x, y + 2);
      c.quadraticCurveTo(x + d * 9 * s, y - 20 * s, x + d * 21 * s, y - (22 - Math.abs(d) * 9) * s);
    }
    c.stroke();
    return;
  }
  const h = (14 + k * 14) * s;
  c.strokeStyle = '#4fae37'; c.lineWidth = 3;
  c.beginPath(); c.moveTo(x, y + 2); c.lineTo(x + 2, y - h); c.stroke();
  c.fillStyle = PETALS[Math.floor(k * 40) % 4];
  for (let i = 0; i < 5; i++) {
    const a = i * 1.257 + k * 6;
    circle(c, x + 2 + Math.cos(a) * 4.6 * s, y - h + Math.sin(a) * 4.6 * s, 3.9 * s);
    c.fill();
  }
  c.fillStyle = '#ffab2e';
  circle(c, x + 2, y - h, 3 * s); c.fill();
}

function fossil(c, s) {
  // A spiral shell, for the curious.
  c.strokeStyle = 'rgba(255,226,170,.6)';
  c.lineWidth = 3.5;
  c.beginPath();
  for (let a = 0; a < 13; a += 0.3) c.lineTo(s.x + Math.cos(a + s.a) * a * s.r * 0.075, s.y + Math.sin(a + s.a) * a * s.r * 0.075);
  c.stroke();
}

function paintNotch(c, [x0, x1]) {
  const y = 72;
  c.fillStyle = gradient(c, 0, 0, 0, y, '#7a6a8c', '#4c4263');
  c.fillRect(x0, 3, x1 - x0, y);
  c.fillStyle = '#8f8aa6';
  c.fillRect(x0 - 14, 0, 14, y + 16); c.fillRect(x1, 0, 14, y + 16); c.fillRect(x0 - 14, y, x1 - x0 + 28, 18);
  c.fillStyle = '#c3c0d3';
  c.fillRect(x0 - 14, 0, 14, 5); c.fillRect(x1, 0, 14, 5);
  c.fillStyle = 'rgba(40,20,60,.35)';
  c.fillRect(x0 - 14, 34, 14, 3); c.fillRect(x1, 34, 14, 3);
}

function paintTower(c, r) {
  const { x, w } = r, y = -640, bottom = 6, top = y + 90;
  c.fillStyle = gradient(c, x, 0, x + w, 0, '#d8d3e4', '#b9b3cd', '#8e87ab');
  c.fillRect(x, top, w, r.y + r.h - top);
  // Door jambs and the dark doorway behind the gate.
  c.fillStyle = '#4c4263';
  c.fillRect(x, r.y + r.h - 2, w, bottom - (r.y + r.h));
  const rand = seeded(8);
  for (let by = top + 8; by < r.y + r.h - 12; by += 26) {
    for (let bx = x + ((by / 26) & 1 ? 6 : 22); bx < x + w - 24; bx += 36) {
      const q = rand();
      if (q < 0.45) continue;
      c.fillStyle = q > 0.72 ? 'rgba(255,255,255,.28)' : 'rgba(75,60,110,.18)';
      roundRect(c, bx, by, 28, 17, 5); c.fill();
    }
  }
  c.fillStyle = '#c9c3da';
  roundRect(c, x - 14, r.y + r.h - 20, w + 28, 24, 7); c.fill();
  c.fillStyle = 'rgba(75,60,110,.35)';
  c.fillRect(x - 8, r.y + r.h - 1, w + 16, 5);
  // Window, battlements and roof.
  c.fillStyle = '#4c4263';
  for (const wy of [-300, -460]) {
    c.beginPath(); c.arc(x + w / 2, wy, 15, Math.PI, 0); c.lineTo(x + w / 2 + 15, wy + 34); c.lineTo(x + w / 2 - 15, wy + 34); c.fill();
  }
  c.fillStyle = '#ffd98a';
  c.beginPath(); c.arc(x + w / 2, -300, 10, Math.PI, 0); c.lineTo(x + w / 2 + 10, -270); c.lineTo(x + w / 2 - 10, -270); c.fill();
  c.fillStyle = '#c9c3da';
  roundRect(c, x - 16, top - 14, w + 32, 26, 6); c.fill();
  c.fillStyle = gradient(c, x - 20, 0, x + w + 20, 0, '#ff8a66', '#e2503f', '#b83645');
  c.beginPath(); c.moveTo(x - 28, top - 10); c.quadraticCurveTo(x + w / 2 - 14, top - 60, x + w / 2, top - 150); c.quadraticCurveTo(x + w / 2 + 14, top - 60, x + w + 28, top - 10); c.fill();
  // Ivy
  for (let i = 0; i < 34; i++) {
    const a = i / 34;
    c.fillStyle = i % 3 ? '#4faa3d' : '#7ccc48';
    ellipse(c, x + 6 + Math.sin(i * 1.7) * 14 + a * 10, r.y + r.h - 24 - a * 270, 9, 6, i); c.fill();
  }
}
