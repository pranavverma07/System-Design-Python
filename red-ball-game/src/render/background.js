// Sky and parallax hills. Each layer is painted once into a tileable strip.
import { TAU, circle, ellipse, gradient, makeCanvas, seeded } from './util.js';

const TILE = 1800;
const TOP = 420; // strip height above its base line
const H = 640;

const SKY = ['#2fa9e6', '#6fd0f2', '#c4eef0', '#fff0c4', '#ffe0a3'];

export class Background {
  constructor() {
    this.layers = [
      { k: 0.06, base: 70, paint: paintPeaks, fill: '#9ad3e2' },
      { k: 0.16, base: 105, paint: paintFar, fill: '#6fc3b4' },
      { k: 0.32, base: 150, paint: paintNear, fill: '#3c9f7f' },
    ];
    this.clouds = [
      [100, -330, 1.1], [620, -250, 0.7], [1040, -390, 1.25], [1530, -290, 0.85], [1900, -420, 0.7],
    ];
  }

  resize(scale, pxW, pxH) {
    this.scale = scale;
    // Strips are drawn soft and far away, so a lower resolution is enough.
    this.res = Math.min(scale, 1.1);
    this.sky = makeCanvas(4, pxH);
    const s = this.sky.getContext('2d');
    s.fillStyle = gradient(s, 0, 0, 0, pxH * 0.8, ...SKY);
    s.fillRect(0, 0, 4, pxH);
    this.pxW = pxW;
    this.pxH = pxH;
    for (const l of this.layers) {
      l.img = makeCanvas(TILE * this.res, H * this.res);
      const c = l.img.getContext('2d');
      c.scale(this.res, this.res);
      c.translate(0, TOP);
      l.paint(c);
    }
    this.cloud = makeCanvas(300 * this.res, 150 * this.res);
    const c = this.cloud.getContext('2d');
    c.scale(this.res, this.res);
    paintCloud(c);
    this.sun = makeCanvas(256, 256);
    const u = this.sun.getContext('2d');
    const g = u.createRadialGradient(128, 128, 20, 128, 128, 128);
    g.addColorStop(0, 'rgba(255,250,220,1)');
    g.addColorStop(0.24, 'rgba(255,246,200,1)');
    g.addColorStop(0.27, 'rgba(255,240,180,.45)');
    g.addColorStop(1, 'rgba(255,240,180,0)');
    u.fillStyle = g;
    u.fillRect(0, 0, 256, 256);
  }

  /** ctx is in view units with the origin at the centre of the view. */
  draw(ctx, camX, camY, w, h, time) {
    ctx.drawImage(this.sky, -w / 2, -h / 2, w, h);
    const sunS = 420;
    ctx.drawImage(this.sun, w * 0.24 - sunS / 2 - camX * 0.006, -h * 0.3 - sunS / 2, sunS, sunS);

    const rays = ctx.globalAlpha;
    const horizon = h * 0.12;
    const span = 2100;
    for (const [i, [x, y, s]] of this.clouds.entries()) {
      const drift = x - camX * 0.04 - time * (5 + i);
      const cx = ((((drift + span / 2) % span) + span) % span) - span / 2;
      if (cx < -w / 2 - 300 || cx > w / 2 + 10) continue;
      ctx.drawImage(this.cloud, cx, horizon + y - camY * 0.04, 300 * s, 150 * s);
    }
    ctx.globalAlpha = rays;

    for (const l of this.layers) {
      const y = horizon + l.base - (camY + 100) * l.k * 0.7;
      const off = ((camX * l.k) % TILE + TILE) % TILE;
      for (let x = -w / 2 - off; x < w / 2; x += TILE) {
        if (x + TILE > -w / 2) ctx.drawImage(l.img, x, y - TOP, TILE + 0.6, H);
      }
      const bottom = y - TOP + H - 1;
      if (bottom < h / 2) {
        ctx.fillStyle = l.fill;
        ctx.fillRect(-w / 2, bottom, w, h / 2 - bottom);
      }
      if (l.k === 0.16) this.#windmill(ctx, x0(camX, l.k, 1120, w), y - 128, time);
    }
  }

  #windmill(ctx, x, y, t) {
    ctx.save();
    ctx.translate(x, y);
    ctx.fillStyle = '#fbe6c6';
    ctx.beginPath();
    ctx.moveTo(-15, 62); ctx.lineTo(-9, 0); ctx.lineTo(9, 0); ctx.lineTo(15, 62);
    ctx.fill();
    ctx.fillStyle = '#e8775f';
    ctx.beginPath();
    ctx.moveTo(-13, 2); ctx.quadraticCurveTo(0, -24, 13, 2);
    ctx.fill();
    ctx.fillStyle = '#8c6a5d';
    ctx.fillRect(-4, 44, 8, 18);
    ctx.translate(0, -4);
    ctx.rotate(t * 0.5);
    for (let i = 0; i < 4; i++) {
      ctx.rotate(TAU / 4);
      ctx.fillStyle = '#fffaf0';
      ctx.fillRect(2, -44, 10, 36);
      ctx.fillStyle = '#b98f74';
      ctx.fillRect(-1, -46, 3, 46);
    }
    ctx.restore();
  }
}

function x0(camX, k, at, w) {
  const v = (((at - camX * k + w / 2 + 100) % TILE) + TILE) % TILE;
  return v - w / 2 - 100;
}

const wave = (x, parts) => parts.reduce((s, [n, a, p]) => s + a * Math.sin((x / TILE) * TAU * n + p), 0);

function ridge(c, f, fill) {
  c.beginPath();
  c.moveTo(0, H);
  for (let x = 0; x <= TILE; x += 6) c.lineTo(x, f(x));
  c.lineTo(TILE, H);
  c.fillStyle = fill;
  c.fill();
}

/** Repeats things near the seam so the strip tiles cleanly. */
function wrapped(x, reach, draw) {
  draw(x);
  if (x < reach) draw(x + TILE);
  if (x > TILE - reach) draw(x - TILE);
}

function paintPeaks(c) {
  const rand = seeded(5);
  const peaks = [];
  for (let i = 0; i < 9; i++) peaks.push([i * 200 + rand() * 90, 170 + rand() * 170, 190 + rand() * 90]);
  for (const [px, ph, pw] of peaks) {
    wrapped(px, 300, (x) => {
      c.fillStyle = gradient(c, 0, -ph, 0, 120, '#b9e2ee', '#9ad3e2');
      c.beginPath();
      c.moveTo(x - pw, 220);
      c.quadraticCurveTo(x - pw * 0.25, -ph * 0.55, x - 14, -ph);
      c.quadraticCurveTo(x, -ph - 12, x + 14, -ph);
      c.quadraticCurveTo(x + pw * 0.3, -ph * 0.5, x + pw, 220);
      c.fill();
      c.fillStyle = 'rgba(255,255,255,.75)';
      c.beginPath();
      c.moveTo(x - 14, -ph);
      c.quadraticCurveTo(x, -ph - 12, x + 14, -ph);
      c.lineTo(x + 38, -ph + 48);
      c.lineTo(x + 16, -ph + 36); c.lineTo(x + 2, -ph + 58); c.lineTo(x - 14, -ph + 34); c.lineTo(x - 32, -ph + 46);
      c.fill();
    });
  }
  c.fillStyle = '#9ad3e2';
  c.fillRect(0, 80, TILE, H);
}

function paintFar(c) {
  const back = (x) => -110 + wave(x, [[2, 34, 0.4], [5, 14, 2]]);
  const front = (x) => -40 + wave(x, [[1, 26, 2], [3, 26, 1], [7, 6, 0]]);
  ridge(c, back, gradient(c, 0, -170, 0, 60, '#a5dcb9', '#83cdb8'));
  const rand = seeded(11);
  for (let i = 0; i < 46; i++) {
    const x = rand() * TILE, s = 9 + rand() * 9;
    wrapped(x, 40, (q) => blob(c, q, back(x) + 4, s, '#79c5a4', '#8fd4ac'));
  }
  ridge(c, front, gradient(c, 0, -90, 0, 130, '#8ed6a0', '#6fc3b4'));
  for (let i = 0; i < 60; i++) {
    const x = rand() * TILE, s = 11 + rand() * 13;
    wrapped(x, 40, (q) => blob(c, q, front(x) + 5, s, '#5fb793', '#79c99a'));
  }
}

function paintNear(c) {
  const rand = seeded(23);
  const top = (x) => -50 + wave(x, [[1, 38, 0], [2, 26, 1.2], [5, 9, 2.4]]);
  for (let i = 0; i < 44; i++) {
    const x = (i + rand()) * (TILE / 44), s = 24 + rand() * 24;
    wrapped(x, 120, (q) => (rand() < 0.4 ? pine(c, q, top(x) + 12, s * 1.15) : blob(c, q, top(x) + 8, s, '#3f9e78', '#58b384')));
  }
  ridge(c, top, gradient(c, 0, -120, 0, 170, '#62bd7d', '#3c9f7f'));
  c.strokeStyle = 'rgba(190,240,150,.55)';
  c.lineWidth = 6;
  c.beginPath();
  for (let x = 0; x <= TILE; x += 6) c.lineTo(x, top(x) + 3);
  c.stroke();
  for (let i = 0; i < 26; i++) {
    const x = rand() * TILE, y = top(x) + 45 + rand() * 90;
    wrapped(x, 90, (q) => {
      c.fillStyle = 'rgba(40,130,105,.28)';
      ellipse(c, q, y, 30 + rand() * 40, 8 + rand() * 8);
      c.fill();
    });
  }
}

function blob(c, x, y, s, dark, light) {
  c.fillStyle = dark;
  c.fillRect(x - s * 0.1, y - s, s * 0.2, s * 1.1);
  circle(c, x, y - s * 1.5, s);
  c.fill();
  c.fillStyle = light;
  circle(c, x + s * 0.2, y - s * 1.7, s * 0.66);
  c.fill();
}

function pine(c, x, y, s) {
  c.fillStyle = '#358f70';
  for (let i = 0; i < 3; i++) {
    const w = s * (0.95 - i * 0.22), top = y - s * (1.3 + i * 0.62);
    c.beginPath();
    c.moveTo(x - w, top + s * 0.95);
    c.quadraticCurveTo(x, top + s * 1.1, x + w, top + s * 0.95);
    c.lineTo(x, top - s * 0.15);
    c.fill();
  }
}

function paintCloud(c) {
  const puffs = [[70, 92, 38], [118, 66, 50], [178, 74, 44], [226, 98, 32], [148, 100, 40]];
  c.fillStyle = 'rgba(178,222,240,.9)';
  for (const [x, y, r] of puffs) { circle(c, x, y + 7, r); c.fill(); }
  c.fillStyle = '#fff';
  for (const [x, y, r] of puffs) { circle(c, x, y, r); c.fill(); }
  c.globalCompositeOperation = 'destination-out';
  c.fillStyle = gradient(c, 0, 105, 0, 145, 'rgba(0,0,0,0)', 'rgba(0,0,0,1)');
  c.fillRect(0, 105, 300, 60);
}
