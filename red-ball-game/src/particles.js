// One pooled particle system for dust, sparkles, splashes and confetti.
const MAX = 260;
const TAU = Math.PI * 2;
const rnd = (a, b) => a + Math.random() * (b - a);

export class Particles {
  constructor() {
    this.list = [];
  }

  clear() {
    this.list.length = 0;
  }

  add(p) {
    if (this.list.length >= MAX) this.list.shift();
    this.list.push({ vx: 0, vy: 0, g: 0, drag: 0, r: 5, grow: 0, life: 0.5, t: 0, spin: 0, a: 0, shape: 'dot', ...p });
  }

  burst(n, x, y, make) {
    for (let i = 0; i < n; i++) this.add({ x, y, ...make(i, n) });
  }

  dust(x, y, n = 6, power = 1) {
    this.burst(n, x, y, (i) => ({
      vx: (i % 2 ? 1 : -1) * rnd(40, 170) * power, vy: rnd(-60, -5), drag: 4, r: rnd(5, 11), grow: 12, life: rnd(0.25, 0.5), color: '#fff3d6', fade: 0.75,
    }));
  }

  sparkle(x, y, color, n = 9) {
    this.burst(n, x, y, (i, m) => {
      const a = (i / m) * TAU + rnd(-0.2, 0.2), v = rnd(110, 230);
      return { vx: Math.cos(a) * v, vy: Math.sin(a) * v, drag: 4, r: rnd(5, 9), life: rnd(0.35, 0.6), color, shape: 'spark', a };
    });
    this.add({ x, y, r: 12, grow: 150, life: 0.3, color, shape: 'ring' });
  }

  shards(x, y, colors, n = 18) {
    this.burst(n, x, y, () => ({
      vx: rnd(-330, 330), vy: rnd(-560, -60), g: 1500, r: rnd(5, 12), life: rnd(0.6, 1), color: colors[(Math.random() * colors.length) | 0], shape: 'chip', spin: rnd(-12, 12), a: rnd(0, TAU),
    }));
  }

  splash(x, y) {
    this.burst(20, x, y, () => ({
      vx: rnd(-190, 190), vy: rnd(-560, -160), g: 1500, r: rnd(4, 10), life: rnd(0.5, 0.9), color: Math.random() < 0.5 ? '#d8fbff' : '#7fe0ee',
    }));
  }

  confetti(x, y) {
    const colors = ['#ff4b3e', '#ffd23f', '#3ec6ff', '#7ddc4a', '#ff8ad1', '#ffffff'];
    this.burst(70, x, y, (i) => ({
      vx: rnd(-380, 380), vy: rnd(-900, -250), g: 800, drag: 1.2, r: rnd(5, 9), life: rnd(1.4, 2.6), color: colors[i % 6], shape: 'chip', spin: rnd(-10, 10), a: rnd(0, TAU),
    }));
  }

  step(dt) {
    let n = 0;
    for (const p of this.list) {
      p.t += dt;
      if (p.t >= p.life) continue;
      p.vy += p.g * dt;
      const d = 1 - Math.min(0.9, p.drag * dt);
      p.vx *= d;
      p.vy *= d;
      p.x += p.vx * dt;
      p.y += p.vy * dt;
      p.r += p.grow * dt;
      p.a += p.spin * dt;
      this.list[n++] = p;
    }
    this.list.length = n;
  }

  draw(ctx) {
    for (const p of this.list) {
      const k = 1 - p.t / p.life;
      ctx.globalAlpha = Math.min(1, k * 2) * (p.fade ?? 1);
      ctx.fillStyle = ctx.strokeStyle = p.color;
      if (p.shape === 'chip') {
        const c = Math.cos(p.a), s = Math.sin(p.a);
        ctx.save();
        ctx.transform(c, s, -s * 0.6, c * 0.6, p.x, p.y);
        ctx.fillRect(-p.r, -p.r * 0.6, p.r * 2, p.r * 1.2);
        ctx.restore();
      } else if (p.shape === 'spark') {
        const l = p.r * 2.2 * k;
        ctx.lineWidth = p.r * 0.7 * k;
        ctx.lineCap = 'round';
        ctx.beginPath();
        ctx.moveTo(p.x, p.y);
        ctx.lineTo(p.x + Math.cos(p.a) * l, p.y + Math.sin(p.a) * l);
        ctx.stroke();
      } else {
        ctx.beginPath();
        ctx.arc(p.x, p.y, p.r * (p.shape === 'ring' || p.grow ? 1 : k), 0, TAU);
        if (p.shape === 'ring') {
          ctx.lineWidth = 7 * k;
          ctx.stroke();
        } else ctx.fill();
      }
    }
    ctx.globalAlpha = 1;
  }
}
