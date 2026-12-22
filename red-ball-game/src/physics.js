// Geometry helpers and the static terrain collider. No DOM access.

const BUCKET = 128;

export const clamp = (v, a, b) => (v < a ? a : v > b ? b : v);
export const lerp = (a, b, t) => a + (b - a) * t;
export const approach = (v, target, d) =>
  v < target ? Math.min(v + d, target) : Math.max(v - d, target);

/** Contact of a circle with a segment, or null. Normal points at the circle. */
export function circleSegment(cx, cy, r, ax, ay, bx, by) {
  const dx = bx - ax, dy = by - ay;
  const len2 = dx * dx + dy * dy;
  const t = len2 ? clamp(((cx - ax) * dx + (cy - ay) * dy) / len2, 0, 1) : 0;
  return contact(cx, cy, r, ax + dx * t, ay + dy * t);
}

/** Contact of a circle with an axis-aligned rect {x, y, w, h}, or null. */
export function circleRect(cx, cy, r, b) {
  const px = clamp(cx, b.x, b.x + b.w), py = clamp(cy, b.y, b.y + b.h);
  if (px === cx && py === cy) {
    // Centre is inside: leave through the nearest face.
    const l = cx - b.x, rt = b.x + b.w - cx, t = cy - b.y, bt = b.y + b.h - cy;
    const m = Math.min(l, rt, t, bt);
    if (m === t) return { nx: 0, ny: -1, pen: r + t };
    if (m === l) return { nx: -1, ny: 0, pen: r + l };
    if (m === rt) return { nx: 1, ny: 0, pen: r + rt };
    return { nx: 0, ny: 1, pen: r + bt };
  }
  return contact(cx, cy, r, px, py);
}

function contact(cx, cy, r, px, py) {
  const nx = cx - px, ny = cy - py;
  const d2 = nx * nx + ny * ny;
  if (d2 >= r * r || d2 === 0) return null;
  const d = Math.sqrt(d2);
  return { nx: nx / d, ny: ny / d, pen: r - d };
}

/**
 * Islands are lists of [x, y] control points, left to right. Points with
 * different x are joined by a smooth S-curve; equal x makes a vertical wall.
 */
export class Terrain {
  constructor(islands, bottom) {
    this.bottom = bottom;
    this.buckets = new Map();
    this.islands = islands.map((points) => {
      const top = smooth(points);
      const first = top[0], last = top[top.length - 1];
      const outline = [[first[0], bottom], ...top, [last[0], bottom]];
      for (let i = 1; i < outline.length; i++) this.#add(outline[i - 1], outline[i]);
      return { top, x0: first[0], x1: last[0] };
    });
  }

  #add(a, b) {
    const seg = { ax: a[0], ay: a[1], bx: b[0], by: b[1] };
    const from = Math.floor(Math.min(a[0], b[0]) / BUCKET);
    const to = Math.floor(Math.max(a[0], b[0]) / BUCKET);
    for (let i = from; i <= to; i++) {
      if (!this.buckets.has(i)) this.buckets.set(i, []);
      this.buckets.get(i).push(seg);
    }
  }

  /** Calls fn(segment) for each segment near [x0, x1]. */
  each(x0, x1, fn) {
    const to = Math.floor(x1 / BUCKET);
    for (let i = Math.floor(x0 / BUCKET); i <= to; i++) {
      const list = this.buckets.get(i);
      if (list) for (const s of list) fn(s);
    }
  }

  /** Surface height at x (the higher side of a wall), or null over a gap. */
  heightAt(x) {
    let best = null;
    const list = this.buckets.get(Math.floor(x / BUCKET));
    if (list) {
      for (const s of list) {
        if (s.bx <= s.ax || x < s.ax || x > s.bx) continue;
        const y = lerp(s.ay, s.by, (x - s.ax) / (s.bx - s.ax));
        if (best === null || y < best) best = y;
      }
    }
    return best;
  }
}

function smooth(points) {
  const out = [points[0]];
  for (let i = 1; i < points.length; i++) {
    const [ax, ay] = points[i - 1], [bx, by] = points[i];
    if (ax !== bx && ay !== by) {
      const n = Math.max(2, Math.round((bx - ax) / 14));
      for (let k = 1; k < n; k++) {
        const t = k / n;
        out.push([lerp(ax, bx, t), lerp(ay, by, (1 - Math.cos(t * Math.PI)) / 2)]);
      }
    }
    out.push([bx, by]);
  }
  return out;
}
