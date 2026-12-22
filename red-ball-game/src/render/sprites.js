// Everything that moves. Each function draws at the given world position.
import { TAU, circle, ellipse, gradient, makeCanvas, roundRect, seeded } from './util.js';

/** The hero. `mood`: normal | jump | scared | happy. */
export function drawBall(ctx, b) {
  const { x, y, r, angle, squash = 0, mood = 'normal', look = 0, lookY = 0, blink = false } = b;
  ctx.save();
  ctx.translate(x, y + (squash < 0 ? -squash * r : 0));
  ctx.scale(1 - squash * 0.7, 1 + squash);

  const g = ctx.createRadialGradient(-r * 0.35, -r * 0.45, r * 0.1, 0, 0, r * 1.05);
  g.addColorStop(0, '#ff7d63');
  g.addColorStop(0.45, '#f5392f');
  g.addColorStop(1, '#c4152c');
  ctx.fillStyle = g;
  circle(ctx, 0, 0, r);
  ctx.fill();

  ctx.save();
  ctx.rotate(angle);
  // A belly patch and freckles make the rolling easy to read.
  ctx.save();
  circle(ctx, 0, 0, r);
  ctx.clip();
  ctx.fillStyle = 'rgba(140,5,35,.28)';
  ellipse(ctx, 0, r * 1.02, r * 0.95, r * 0.46);
  ctx.fill();
  ctx.fillStyle = 'rgba(255,190,150,.35)';
  ellipse(ctx, 0, -r * 1.02, r * 0.6, r * 0.24);
  ctx.fill();
  ctx.restore();

  // Pupils keep looking where we are going, whichever way up the face is.
  const c = Math.cos(-angle), s = Math.sin(-angle);
  const lx = (look * c - lookY * s) * r * 0.11, ly = (look * s + lookY * c) * r * 0.11;
  const big = mood === 'scared' ? 1.16 : 1;
  for (const side of [-1, 1]) {
    const ex = side * r * 0.34, ey = -r * 0.14;
    const rx = r * 0.275 * big, ry = r * 0.35 * big;
    if (blink || mood === 'happy') {
      ctx.strokeStyle = '#5a0b1e';
      ctx.lineWidth = r * 0.1;
      ctx.lineCap = 'round';
      ctx.beginPath();
      if (mood === 'happy') ctx.arc(ex, ey + r * 0.1, r * 0.2, Math.PI * 1.1, Math.PI * 1.9);
      else ctx.arc(ex, ey - r * 0.06, r * 0.2, Math.PI * 0.15, Math.PI * 0.85);
      ctx.stroke();
      continue;
    }
    ctx.fillStyle = 'rgba(120,0,25,.35)';
    ellipse(ctx, ex, ey + r * 0.04, rx * 1.1, ry * 1.08);
    ctx.fill();
    ctx.fillStyle = '#fff';
    ellipse(ctx, ex, ey, rx, ry);
    ctx.fill();
    ctx.fillStyle = '#2a1020';
    ellipse(ctx, ex + lx - side * r * 0.03, ey + ly + r * 0.02, r * 0.145, r * (mood === 'scared' ? 0.15 : 0.19));
    ctx.fill();
    ctx.fillStyle = '#fff';
    circle(ctx, ex + lx - r * 0.05, ey + ly - r * 0.06, r * 0.055);
    ctx.fill();
  }
  ctx.fillStyle = '#6d0a20';
  ctx.strokeStyle = '#6d0a20';
  ctx.lineWidth = r * 0.085;
  ctx.lineCap = 'round';
  ctx.beginPath();
  if (mood === 'normal') {
    ctx.arc(0, r * 0.26, r * 0.24, Math.PI * 0.16, Math.PI * 0.84);
    ctx.stroke();
  } else if (mood === 'scared') {
    ctx.ellipse(0, r * 0.5, r * 0.12, r * 0.15, 0, 0, TAU);
    ctx.fill();
  } else {
    ctx.arc(0, r * 0.3, r * 0.27, 0, Math.PI);
    ctx.closePath();
    ctx.fill();
    ctx.fillStyle = '#ff8d8d';
    ellipse(ctx, 0, r * 0.49, r * 0.14, r * 0.07);
    ctx.fill();
  }
  ctx.restore();

  // Light does not roll: rim shade and highlight stay put.
  ctx.strokeStyle = 'rgba(110,0,30,.5)';
  ctx.lineWidth = r * 0.09;
  circle(ctx, 0, 0, r * 0.955);
  ctx.stroke();
  ctx.strokeStyle = 'rgba(255,190,150,.5)';
  ctx.lineWidth = r * 0.07;
  ctx.beginPath();
  ctx.arc(0, 0, r * 0.86, 0.5, 1.5);
  ctx.stroke();
  ctx.fillStyle = 'rgba(255,255,255,.75)';
  ellipse(ctx, -r * 0.42, -r * 0.62, r * 0.24, r * 0.12, -0.6);
  ctx.fill();
  ctx.restore();
}

export function drawShadow(ctx, x, y, w, alpha) {
  ctx.fillStyle = `rgba(35,60,20,${alpha})`;
  ellipse(ctx, x, y + 3, w, w * 0.2);
  ctx.fill();
}

/** Grump: a sulky little block that stomps back and forth. */
export function drawEnemy(ctx, e, x, y) {
  const squashT = e.dead ? Math.min(1, e.t / 0.12) : 0;
  if (e.dead && e.t > 0.55) return;
  const walk = e.t * e.speed * 0.11;
  ctx.save();
  ctx.translate(x, y);
  if (e.dead) ctx.globalAlpha = Math.min(1, (0.55 - e.t) * 4);
  const bob = e.dead ? 0 : Math.abs(Math.sin(walk)) * 3.5;
  const sy = 1 - squashT * 0.72, sx = 1 + squashT * 0.45;

  ctx.fillStyle = '#2b2158';
  for (const s of [-1, 1]) {
    const lift = e.dead ? 0 : Math.max(0, Math.sin(walk + (s > 0 ? Math.PI : 0))) * 6;
    ellipse(ctx, s * 13 + e.dir * 2, -4 - lift, 11, 6);
    ctx.fill();
  }
  ctx.translate(0, -6 - bob);
  ctx.scale(sx * e.dir, sy);
  ctx.rotate(e.dead ? 0 : Math.sin(walk) * 0.05);
  // Stubby horns
  ctx.fillStyle = '#ffd98a';
  for (const s of [-1, 1]) {
    ctx.beginPath();
    ctx.moveTo(s * 10, -42);
    ctx.quadraticCurveTo(s * 17, -50, s * 22, -58);
    ctx.quadraticCurveTo(s * 27, -46, s * 23, -37);
    ctx.fill();
  }
  ctx.fillStyle = gradient(ctx, 0, -46, 0, 0, '#8d6be0', '#6547bd', '#452f8f');
  roundRect(ctx, -26, -45, 52, 45, 14);
  ctx.fill();
  ctx.strokeStyle = '#352272';
  ctx.lineWidth = 3;
  ctx.stroke();
  ctx.fillStyle = 'rgba(255,255,255,.28)';
  ellipse(ctx, -9, -38, 11, 3.6, -0.1);
  ctx.fill();
  for (const [ex, r] of [[-3, 8], [14, 8]]) {
    ctx.fillStyle = '#fffbe0';
    circle(ctx, ex, -25, r); ctx.fill();
    ctx.fillStyle = '#24144f';
    if (e.dead) {
      ctx.fillRect(ex - 5, -27, 10, 4);
    } else {
      circle(ctx, ex + 2.5, -24, 3.6); ctx.fill();
    }
  }
  ctx.strokeStyle = '#24144f';
  ctx.lineWidth = 5;
  ctx.lineCap = 'round';
  ctx.beginPath();
  ctx.moveTo(-13, -37); ctx.lineTo(3, -31.5);
  ctx.moveTo(24, -37); ctx.lineTo(10, -31.5);
  ctx.stroke();
  ctx.fillStyle = '#24144f';
  roundRect(ctx, -6, -13, 23, 7, 3); ctx.fill();
  ctx.fillStyle = '#fff';
  ctx.fillRect(-1, -13, 5, 5); ctx.fillRect(9, -13, 5, 5);
  ctx.restore();
}

export function drawCoin(ctx, x, y, t) {
  const turn = Math.cos(t * 3.4 + x * 0.012);
  const w = Math.max(0.16, Math.abs(turn));
  ctx.save();
  ctx.translate(x, y + Math.sin(t * 2.6 + x * 0.02) * 3);
  ctx.scale(w, 1);
  ctx.fillStyle = '#c96f0a';
  circle(ctx, 1.5, 1.5, 15.5); ctx.fill();
  ctx.fillStyle = '#ffc928';
  circle(ctx, 0, 0, 15); ctx.fill();
  ctx.fillStyle = '#ffe67a';
  circle(ctx, -1, -1, 11); ctx.fill();
  ctx.fillStyle = '#f3a313';
  roundRect(ctx, -3, -7, 6, 14, 3); ctx.fill();
  ctx.fillStyle = 'rgba(255,255,255,.85)';
  ellipse(ctx, -6, -8, 4, 2, -0.7); ctx.fill();
  ctx.restore();
}

export function starPath(ctx, r, inner = 0.52) {
  ctx.beginPath();
  for (let i = 0; i < 10; i++) {
    const a = -Math.PI / 2 + (i * Math.PI) / 5, q = i % 2 ? r * inner : r;
    ctx.lineTo(Math.cos(a) * q, Math.sin(a) * q);
  }
  ctx.closePath();
}

export function drawStar(ctx, x, y, t) {
  ctx.save();
  ctx.translate(x, y + Math.sin(t * 2.2) * 5);
  ctx.globalAlpha = 0.32;
  ctx.fillStyle = '#fff6b8';
  ctx.save();
  ctx.rotate(t * 0.5);
  starPath(ctx, 50, 0.42); ctx.fill();
  ctx.restore();
  ctx.globalAlpha = 1;
  ctx.rotate(Math.sin(t * 1.6) * 0.16);
  ctx.lineJoin = 'round';
  starPath(ctx, 25);
  ctx.strokeStyle = '#d67a00'; ctx.lineWidth = 10; ctx.stroke();
  ctx.strokeStyle = '#ffc21f'; ctx.lineWidth = 5; ctx.stroke();
  ctx.fillStyle = gradient(ctx, 0, -25, 0, 25, '#fff3a0', '#ffc21f'); ctx.fill();
  ctx.fillStyle = '#7a3b00';
  ellipse(ctx, -5, -1, 2.3, 3.6); ctx.fill();
  ellipse(ctx, 5, -1, 2.3, 3.6); ctx.fill();
  ctx.restore();
}

export function heartPath(ctx, s) {
  ctx.beginPath();
  ctx.moveTo(0, s * 0.9);
  ctx.bezierCurveTo(-s * 1.5, -s * 0.1, -s * 0.8, -s * 1.15, 0, -s * 0.4);
  ctx.bezierCurveTo(s * 0.8, -s * 1.15, s * 1.5, -s * 0.1, 0, s * 0.9);
}

export function drawHeart(ctx, x, y, t) {
  const k = 1 + Math.max(0, Math.sin(t * 5)) * 0.12;
  ctx.save();
  ctx.translate(x, y + Math.sin(t * 2) * 4);
  ctx.scale(k, k);
  ctx.lineJoin = 'round';
  heartPath(ctx, 20);
  ctx.strokeStyle = '#fff'; ctx.lineWidth = 8; ctx.stroke();
  ctx.fillStyle = gradient(ctx, 0, -18, 0, 18, '#ff7fa5', '#ee2f63'); ctx.fill();
  ctx.fillStyle = 'rgba(255,255,255,.8)';
  ellipse(ctx, -8, -8, 4.5, 3, -0.6); ctx.fill();
  ctx.restore();
}

export function drawPlank(ctx, x, y, w, style = 'wood') {
  const h = 24;
  const [light, mid, dark] = style === 'mover' ? ['#ffe08a', '#f2b233', '#b87413'] : ['#eab676', '#c98647', '#8a5130'];
  ctx.fillStyle = 'rgba(50,30,50,.18)';
  roundRect(ctx, x + 4, y + 7, w - 8, h, 9); ctx.fill();
  ctx.fillStyle = dark;
  roundRect(ctx, x, y + 2, w, h, 10); ctx.fill();
  ctx.fillStyle = mid;
  roundRect(ctx, x, y, w, h - 6, 9); ctx.fill();
  ctx.fillStyle = light;
  roundRect(ctx, x + 3, y, w - 6, 6, 3); ctx.fill();
  if (style === 'mover') {
    ctx.fillStyle = '#7b4a12';
    for (const s of [0.22, 0.78]) { circle(ctx, x + w * s, y + 11, 4); ctx.fill(); }
    ctx.strokeStyle = '#fff6d8'; ctx.lineWidth = 4; ctx.lineCap = ctx.lineJoin = 'round';
    ctx.beginPath();
    const m = x + w / 2;
    ctx.moveTo(m - 9, y + 7); ctx.lineTo(m - 15, y + 11.5); ctx.lineTo(m - 9, y + 16);
    ctx.moveTo(m + 9, y + 7); ctx.lineTo(m + 15, y + 11.5); ctx.lineTo(m + 9, y + 16);
    ctx.stroke();
  } else {
    ctx.strokeStyle = 'rgba(90,45,25,.4)'; ctx.lineWidth = 2.5;
    ctx.beginPath();
    for (let q = x + 34; q < x + w - 10; q += 42) { ctx.moveTo(q, y + 3); ctx.lineTo(q, y + h - 6); }
    ctx.stroke();
  }
}

/** The dotted rail a moving platform travels along. */
export function drawRail(ctx, m) {
  const y = m.homeY + 12;
  ctx.strokeStyle = 'rgba(255,255,255,.55)';
  ctx.lineWidth = 5;
  ctx.lineCap = 'round';
  ctx.setLineDash([1, 17]);
  ctx.beginPath();
  ctx.moveTo(m.homeX + m.w / 2, y);
  ctx.lineTo(m.toX + m.w / 2, m.toY + 12);
  ctx.stroke();
  ctx.setLineDash([]);
}

export function drawCrumble(ctx, c, y) {
  if (c.phase === 'gone' && c.t > 1.2) return;
  const jig = c.phase === 'shake' ? Math.sin(c.t * 75) * 3 : 0;
  ctx.save();
  if (c.phase === 'gone') ctx.globalAlpha = Math.max(0, 1 - c.t);
  else if (c.phase === 'idle') ctx.globalAlpha = Math.min(1, c.t * 3 + (c.y === c.homeY && c.t > 0.4 ? 1 : 0));
  const n = 4, w = c.w / n;
  for (let i = 0; i < n; i++) {
    const fall = c.phase === 'gone' ? c.t * (i % 2 ? 60 : -30) : 0;
    ctx.save();
    ctx.translate(c.x + (i + 0.5) * w + jig * (i % 2 ? 1 : -1), y + 11 + fall);
    if (c.phase === 'gone') ctx.rotate(c.t * (i % 2 ? 1.6 : -1.3));
    ctx.fillStyle = '#77718f';
    roundRect(ctx, -w / 2 + 1, -9, w - 2, 23, 7); ctx.fill();
    ctx.fillStyle = '#b8b3c9';
    roundRect(ctx, -w / 2 + 1, -11, w - 2, 18, 7); ctx.fill();
    ctx.fillStyle = '#e4e1ee';
    roundRect(ctx, -w / 2 + 4, -11, w - 8, 5, 2.5); ctx.fill();
    ctx.strokeStyle = 'rgba(80,70,110,.6)'; ctx.lineWidth = 2;
    ctx.beginPath(); ctx.moveTo(-3, -5); ctx.lineTo(2, 0); ctx.lineTo(-2, 6); ctx.stroke();
    ctx.restore();
  }
  ctx.restore();
}

export function drawCrate(ctx, x, y, s) {
  ctx.fillStyle = '#8a4a24';
  roundRect(ctx, x, y, s, s, 8); ctx.fill();
  ctx.fillStyle = gradient(ctx, 0, y, 0, y + s, '#f0b45f', '#d18a3d');
  roundRect(ctx, x + 3, y + 3, s - 6, s - 6, 6); ctx.fill();
  ctx.fillStyle = '#b8702f';
  ctx.fillRect(x + 14, y + 14, s - 28, s - 28);
  ctx.strokeStyle = '#eeb263'; ctx.lineWidth = 11; ctx.lineCap = 'butt';
  ctx.save();
  ctx.beginPath(); ctx.rect(x + 14, y + 14, s - 28, s - 28); ctx.clip();
  ctx.beginPath(); ctx.moveTo(x + 10, y + s - 10); ctx.lineTo(x + s - 10, y + 10); ctx.stroke();
  ctx.restore();
  ctx.strokeStyle = 'rgba(110,55,25,.55)'; ctx.lineWidth = 2.5;
  ctx.strokeRect(x + 14, y + 14, s - 28, s - 28);
  ctx.fillStyle = '#7b4322';
  for (const a of [9, s - 9]) for (const b of [9, s - 9]) { circle(ctx, x + a, y + b, 2.6); ctx.fill(); }
  ctx.fillStyle = 'rgba(255,245,205,.6)';
  roundRect(ctx, x + 6, y + 4, s - 12, 4, 2); ctx.fill();
}

export function drawPlate(ctx, p) {
  const h = 10 - p.down * 7;
  ctx.fillStyle = p.down > 0.5 ? '#7ddc4a' : '#ff5a4a';
  roundRect(ctx, p.x + 12, p.y - h, p.w - 24, h + 3, 4); ctx.fill();
  ctx.fillStyle = 'rgba(255,255,255,.45)';
  ctx.fillRect(p.x + 18, p.y - h + 2, p.w - 36, 2.5);
}

export function drawGate(ctx, g) {
  if (g.h < 3) return;
  ctx.save();
  ctx.beginPath();
  ctx.rect(g.x - 4, g.y, g.w + 8, g.h);
  ctx.clip();
  ctx.translate(0, g.y + g.h - g.h0);
  ctx.fillStyle = '#7b4326';
  ctx.fillRect(g.x, 0, g.w, g.h0);
  ctx.fillStyle = '#b26d3a';
  for (let i = 0; i < 3; i++) ctx.fillRect(g.x + 3 + i * 16.3, 0, 13.5, g.h0 - 4);
  ctx.fillStyle = '#5d5777';
  ctx.fillRect(g.x - 2, 26, g.w + 4, 13); ctx.fillRect(g.x - 2, g.h0 - 42, g.w + 4, 13);
  ctx.fillStyle = '#ffd23f';
  circle(ctx, g.x + g.w / 2, g.h0 * 0.5, 13); ctx.fill();
  ctx.fillStyle = '#5d3b10';
  circle(ctx, g.x + g.w / 2, g.h0 * 0.5 - 3, 4); ctx.fill();
  ctx.fillRect(g.x + g.w / 2 - 2, g.h0 * 0.5 - 1, 4, 9);
  ctx.restore();
}

export function drawBridge(ctx, b, yAt, points) {
  const step = (b.x1 - b.x0) / (points - 1);
  const rope = (dy, color, width) => {
    ctx.strokeStyle = color; ctx.lineWidth = width;
    ctx.beginPath();
    for (let i = 0; i < points; i++) ctx.lineTo(b.x0 + i * step, yAt(i) + dy);
    ctx.stroke();
  };
  ctx.lineCap = ctx.lineJoin = 'round';
  rope(-50, '#9c6b3e', 5);
  ctx.strokeStyle = '#b98654'; ctx.lineWidth = 3;
  ctx.beginPath();
  for (let i = 0; i < points; i++) { ctx.moveTo(b.x0 + i * step, yAt(i) - 50); ctx.lineTo(b.x0 + i * step, yAt(i) + 4); }
  ctx.stroke();
  for (let i = 0; i < points - 1; i++) {
    const y0 = yAt(i), y1 = yAt(i + 1);
    ctx.save();
    ctx.translate(b.x0 + (i + 0.5) * step, (y0 + y1) / 2);
    ctx.rotate(Math.atan2(y1 - y0, step));
    ctx.fillStyle = '#8a5130'; roundRect(ctx, -step / 2 + 1.5, 0, step - 3, 16, 5); ctx.fill();
    ctx.fillStyle = i % 2 ? '#dca25f' : '#cd8f4e'; roundRect(ctx, -step / 2 + 1.5, 0, step - 3, 11, 5); ctx.fill();
    ctx.fillStyle = 'rgba(255,240,200,.4)'; ctx.fillRect(-step / 2 + 6, 1.5, step - 12, 2.5);
    ctx.restore();
  }
  for (const x of [b.x0 - 6, b.x1 + 6]) {
    ctx.fillStyle = '#7b4a2b'; roundRect(ctx, x - 9, b.y - 66, 18, 80, 6); ctx.fill();
    ctx.fillStyle = '#b97b48'; roundRect(ctx, x - 9, b.y - 66, 12, 78, 6); ctx.fill();
    ctx.fillStyle = '#e9c08a'; ellipse(ctx, x, b.y - 65, 9, 4); ctx.fill();
  }
}

export function drawSpring(ctx, s) {
  const k = s.t < 0.7 ? Math.exp(-s.t * 7) * Math.cos(s.t * 32) * 0.42 : Math.sin(s.t * 2) * 0.015;
  ctx.save();
  ctx.translate(s.x, s.y);
  ctx.scale(1 + k * 0.4, 1 - k);
  ctx.fillStyle = gradient(ctx, -18, 0, 18, 0, '#fff3dc', '#e8c9a4');
  ctx.beginPath(); ctx.moveTo(-15, -26); ctx.quadraticCurveTo(-12, -8, -20, 2); ctx.lineTo(20, 2); ctx.quadraticCurveTo(12, -8, 15, -26); ctx.fill();
  ctx.fillStyle = '#c98d6a';
  ellipse(ctx, 0, -19, 42, 8); ctx.fill();
  ctx.fillStyle = gradient(ctx, 0, -50, 0, -14, '#ff8ad1', '#e8439f', '#b32a83');
  ctx.beginPath(); ctx.moveTo(-50, -20); ctx.bezierCurveTo(-50, -56, 50, -56, 50, -20); ctx.quadraticCurveTo(0, -8, -50, -20); ctx.fill();
  ctx.fillStyle = '#fff0fa';
  for (const [x, y, r] of [[-26, -30, 6.5], [2, -37, 8], [29, -29, 6], [-8, -21, 4]]) { ellipse(ctx, x, y, r, r * 0.72); ctx.fill(); }
  ctx.restore();
}

export function drawSpikes(ctx, s) {
  const n = Math.round(s.w / 21), w = s.w / n;
  for (let i = 0; i < n; i++) {
    const x = s.x + i * w, h = i % 2 ? 31 : 36;
    ctx.fillStyle = '#6a6488';
    ctx.beginPath(); ctx.moveTo(x, s.y + 7); ctx.lineTo(x + w / 2, s.y - h); ctx.lineTo(x + w, s.y + 7); ctx.fill();
    ctx.fillStyle = '#cfcbe4';
    ctx.beginPath(); ctx.moveTo(x + 1, s.y + 7); ctx.lineTo(x + w / 2, s.y - h); ctx.lineTo(x + w * 0.52, s.y + 7); ctx.fill();
    ctx.fillStyle = '#ff5a4a';
    ctx.beginPath(); ctx.moveTo(x + w * 0.36, s.y - h + 11); ctx.lineTo(x + w / 2, s.y - h); ctx.lineTo(x + w * 0.64, s.y - h + 11); ctx.fill();
  }
  ctx.fillStyle = '#4b4468';
  roundRect(ctx, s.x - 5, s.y - 1, s.w + 10, 11, 5); ctx.fill();
}

function flag(ctx, x, y, w, h, t, color, dark) {
  ctx.beginPath();
  ctx.moveTo(x, y);
  for (let i = 0; i <= 8; i++) ctx.lineTo(x + (w * i) / 8, y + Math.sin(t * 6 - i * 0.75) * i * 0.75);
  for (let i = 8; i >= 0; i--) ctx.lineTo(x + (w * i) / 8, y + h * (1 - i * 0.03) + Math.sin(t * 6 - i * 0.75) * i * 0.75);
  ctx.closePath();
  ctx.fillStyle = gradient(ctx, x, 0, x + w, 0, color, dark, color);
  ctx.fill();
}

export function drawCheckpoint(ctx, c, t) {
  const up = c.on ? Math.min(1, (t - c.t) * 3.2) : 0;
  const pop = up < 1 ? Math.sin(up * Math.PI) * 0.18 : 0;
  ctx.save();
  ctx.translate(c.x, c.y);
  ctx.fillStyle = '#8a5130'; roundRect(ctx, -5, -100, 10, 104, 4); ctx.fill();
  ctx.fillStyle = '#e0a566'; roundRect(ctx, -5, -100, 5, 102, 2.5); ctx.fill();
  ctx.fillStyle = c.on ? '#ffd23f' : '#d9d4e4';
  circle(ctx, 0, -104, 8.5 * (1 + pop * 2)); ctx.fill();
  const y = -48 - up * 46;
  flag(ctx, 5, y, 46, 30, c.on ? t : t * 0.3, c.on ? '#6fe04f' : '#c9c3da', c.on ? '#35b13f' : '#a9a2c2');
  if (c.on) {
    ctx.strokeStyle = '#fff'; ctx.lineWidth = 5; ctx.lineCap = ctx.lineJoin = 'round';
    ctx.beginPath(); ctx.moveTo(17, y + 15); ctx.lineTo(23, y + 21); ctx.lineTo(34, y + 9); ctx.stroke();
  }
  ctx.restore();
}

export function drawGoal(ctx, x, y, t, wonT) {
  const up = wonT < 0 ? 0.55 : Math.min(1, 0.55 + wonT * 0.9);
  ctx.save();
  ctx.translate(x, y);
  if (wonT < 0) {
    ctx.globalAlpha = 0.3 + Math.sin(t * 3) * 0.08;
    ctx.fillStyle = gradient(ctx, 0, -250, 0, 0, 'rgba(255,250,200,0)', '#fff6b8');
    ctx.beginPath(); ctx.moveTo(-90, 0); ctx.lineTo(-45, -250); ctx.lineTo(45, -250); ctx.lineTo(90, 0); ctx.fill();
    ctx.globalAlpha = 1;
  }
  ctx.fillStyle = '#8e87ab'; ellipse(ctx, 0, 0, 46, 13); ctx.fill();
  ctx.fillStyle = '#c9c3da'; ellipse(ctx, 0, -5, 40, 11); ctx.fill();
  ctx.fillStyle = '#c9ced9'; roundRect(ctx, -6, -210, 12, 206, 5); ctx.fill();
  ctx.fillStyle = '#fff'; roundRect(ctx, -6, -210, 5, 206, 2.5); ctx.fill();
  const fy = -205 * up + 4;
  flag(ctx, 6, fy, 92, 58, t, '#ff5246', '#d3202f');
  ctx.save();
  ctx.translate(48, fy + 29 + Math.sin(t * 6 - 3) * 3);
  ctx.fillStyle = '#ffe067'; starPath(ctx, 17); ctx.fill();
  ctx.restore();
  ctx.fillStyle = '#ffd23f'; circle(ctx, 0, -214, 11); ctx.fill();
  ctx.fillStyle = 'rgba(255,255,255,.8)'; circle(ctx, -3, -217, 3.5); ctx.fill();
  ctx.restore();
}

export function drawSign(ctx, x, y, icon) {
  ctx.save();
  ctx.translate(x, y);
  ctx.fillStyle = '#7b4a2b'; roundRect(ctx, -6, -60, 12, 64, 3); ctx.fill();
  ctx.rotate(-0.03);
  ctx.fillStyle = '#8a5130'; roundRect(ctx, -50, -112, 100, 62, 10); ctx.fill();
  ctx.fillStyle = '#eec083'; roundRect(ctx, -46, -110, 92, 53, 8); ctx.fill();
  ctx.strokeStyle = 'rgba(150,90,45,.35)'; ctx.lineWidth = 2;
  ctx.beginPath(); ctx.moveTo(-38, -92); ctx.lineTo(38, -93); ctx.moveTo(-40, -73); ctx.lineTo(40, -74); ctx.stroke();
  ctx.translate(0, -84);
  const ink = '#6b3417';
  ctx.strokeStyle = ink; ctx.fillStyle = ink; ctx.lineWidth = 7; ctx.lineCap = ctx.lineJoin = 'round';
  const dot = (dx, dy, r = 10) => { ctx.fillStyle = '#e8382f'; circle(ctx, dx, dy, r); ctx.fill(); };
  const line = (...p) => { ctx.beginPath(); for (let i = 0; i < p.length; i += 2) ctx.lineTo(p[i], p[i + 1]); ctx.stroke(); };
  if (icon === 'move') {
    dot(0, 0); line(-21, -9, -31, 0, -21, 9); line(21, -9, 31, 0, 21, 9);
  } else if (icon === 'jump') {
    dot(-14, 10); line(17, 15, 17, -13); line(7, -4, 17, -14, 27, -4);
  } else if (icon === 'stomp') {
    ctx.fillStyle = '#5a3fae'; roundRect(ctx, -12, 4, 24, 16, 5); ctx.fill();
    dot(0, -14, 9); line(28, -14, 28, 10); line(20, 3, 28, 11, 36, 3);
  } else if (icon === 'push') {
    dot(-28, 6); ctx.fillStyle = '#b8702f'; roundRect(ctx, -13, -8, 25, 24, 4); ctx.fill();
    line(20, 4, 36, 4); line(29, -4, 37, 4, 29, 12);
  }
  ctx.restore();
}

export function drawStake(ctx, x, y) {
  ctx.fillStyle = '#7b4a2b'; roundRect(ctx, x - 6, y - 20, 11, 26, 3); ctx.fill();
  ctx.fillStyle = '#e0a566'; ellipse(ctx, x - 0.5, y - 20, 5.5, 3); ctx.fill();
}

// ---- trees: painted once per kind, then swayed with a cheap skew -----------

const TREE_W = 300, TREE_H = 330;
const treeCache = new Map();

export function treeSprite(kind, scale) {
  const key = kind + scale.toFixed(2);
  if (!treeCache.has(key)) {
    const img = makeCanvas(TREE_W * scale, TREE_H * scale), c = img.getContext('2d');
    c.scale(scale, scale);
    c.translate(TREE_W / 2, TREE_H - 6);
    ({ round: paintRound, pine: paintPine, birch: paintBirch })[kind](c);
    treeCache.set(key, img);
  }
  return treeCache.get(key);
}
export const clearTrees = () => treeCache.clear();

export function drawTree(ctx, img, x, y, s, t) {
  ctx.save();
  ctx.translate(x, y + 4);
  ctx.transform(s, 0, Math.sin(t * 1.1 + x * 0.013) * 0.022, s, 0, 0);
  ctx.drawImage(img, -TREE_W / 2, -TREE_H + 6, TREE_W, TREE_H);
  ctx.restore();
}

function trunk(c, w, h, color, light) {
  c.fillStyle = color;
  c.beginPath(); c.moveTo(-w * 1.5, 6); c.quadraticCurveTo(-w * 0.6, -14, -w * 0.6, -h); c.lineTo(w * 0.6, -h); c.quadraticCurveTo(w * 0.6, -14, w * 1.5, 6); c.fill();
  c.fillStyle = light;
  c.beginPath(); c.moveTo(-w * 1.2, 5); c.quadraticCurveTo(-w * 0.5, -14, -w * 0.5, -h); c.lineTo(-w * 0.1, -h); c.quadraticCurveTo(-w * 0.1, -14, -w * 0.5, 5); c.fill();
}

function canopy(c, puffs, [dark, mid, light, hi], seed) {
  for (const [col, dx, dy, k] of [[dark, 3, 9, 1], [mid, 0, 0, 0.97], [light, -5, -9, 0.74]]) {
    c.fillStyle = col;
    for (const [x, y, r] of puffs) { circle(c, x + dx, y + dy, r * k); c.fill(); }
  }
  const rand = seeded(seed);
  c.strokeStyle = hi; c.lineWidth = 4; c.lineCap = 'round';
  for (const [x, y, r] of puffs) {
    for (let i = 0; i < 3; i++) {
      const a = -2.7 + rand() * 1.5, q = r * (0.4 + rand() * 0.25);
      c.beginPath(); c.arc(x - 5, y - 9, q, a, a + 0.38); c.stroke();
    }
  }
}

function paintRound(c) {
  trunk(c, 15, 130, '#8a4f34', '#b57349');
  canopy(c, [[-52, -140, 42], [50, -138, 44], [-30, -188, 48], [34, -192, 46], [0, -150, 52], [0, -228, 40]],
    ['#2f8b45', '#45aa48', '#6cc94b', 'rgba(205,250,130,.8)'], 4);
  c.fillStyle = '#ff6a4d';
  for (const [x, y] of [[-48, -128], [22, -150], [58, -165], [-18, -205], [8, -118]]) { circle(c, x, y, 6.5); c.fill(); }
}

function paintBirch(c) {
  trunk(c, 10, 150, '#d9cfc6', '#fbf6ee');
  c.fillStyle = '#6a5a5e';
  for (const [x, y, w] of [[-6, -30, 8], [0, -58, 7], [-6, -86, 9], [1, -112, 6]]) c.fillRect(x, y, w, 4);
  canopy(c, [[-34, -165, 34], [34, -160, 36], [0, -196, 42], [-16, -236, 32], [18, -240, 28], [0, -268, 22]],
    ['#d58a1c', '#f0ad2c', '#ffcb4a', 'rgba(255,245,180,.85)'], 9);
}

function paintPine(c) {
  trunk(c, 12, 60, '#7b4634', '#a5674a');
  for (let i = 0; i < 4; i++) {
    const y = -44 - i * 56, w = 82 - i * 15, h = 92 - i * 6;
    for (const [col, dy, k] of [['#1d6f5c', 7, 1], ['#2b9170', 0, 1], ['#49b480', -3, 0.62]]) {
      c.fillStyle = col;
      c.beginPath();
      c.moveTo(-w * k - (k < 1 ? 12 : 0), y + dy);
      c.quadraticCurveTo(-w * 0.35, y - 26 + dy, 0, y - h + dy);
      c.quadraticCurveTo(w * 0.35 * k, y - 26 + dy, w * k * (k < 1 ? 0.4 : 1), y + dy);
      c.quadraticCurveTo(0, y + 20 + dy, -w * k - (k < 1 ? 12 : 0), y + dy);
      c.fill();
    }
  }
}

export function drawButterfly(ctx, x, y, t, color) {
  const flap = Math.abs(Math.sin(t * 11));
  ctx.save();
  ctx.translate(x, y);
  ctx.rotate(Math.sin(t) * 0.3);
  ctx.fillStyle = color;
  for (const s of [-1, 1]) {
    ellipse(ctx, s * 6 * flap, -3, 7 * flap + 1, 8, s * 0.5); ctx.fill();
    ellipse(ctx, s * 5 * flap, 5, 5 * flap + 1, 5, 0); ctx.fill();
  }
  ctx.fillStyle = '#4a2a3a';
  roundRect(ctx, -1.5, -7, 3, 14, 1.5); ctx.fill();
  ctx.restore();
}
