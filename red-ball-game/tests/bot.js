// A simple player that reads the world and presses left / right / jump, so
// tests can prove the level is finishable with the real controls and physics.

export function createBot() {
  let held = 0;
  let from = null; // platform we last stood on
  return (world) => {
    const b = world.ball;
    const y = b.y + b.r;
    let right = true, left = false, jump = false;

    const ground = (x) => {
      let h = world.terrain.heightAt(x);
      const add = (t) => { if (t >= y - 12 && (h === null || t < h || h < y - 12)) h = t; };
      for (const m of world.movers) if (x > m.x && x < m.x + m.w) add(m.y);
      for (const c of world.crumbles) if (c.phase !== 'gone' && x > c.x && x < c.x + c.w) add(c.y);
      for (const c of world.crates) if (x > c.x && x < c.x + c.w) add(c.y);
      for (const br of world.bridges) if (x >= br.x0 && x <= br.x1) add(br.y);
      return h;
    };

    const onMover = b.grounded && world.movers.includes(b.ground);
    if (b.grounded) {
      from = [...world.movers, ...world.crumbles].find((p) => b.x > p.x - 20 && b.x < p.x + p.w + 20 && Math.abs(p.y - y) < 8) || null;
      const ahead = ground(b.x + 34);
      if (ahead === null || ahead > y + 60) {
        jump = true;
      }
      // Wait at the edge until the moving platform is close.
      const m = world.movers.find((p) => p.homeX - b.x > 0 && p.homeX - b.x < 95);
      if (m && m.x - b.x > 110) {
        right = jump = false;
        left = b.vx > 20;
      }
      // On it: hold still until the far side is in range.
      if (onMover && world.terrain.heightAt(b.x + 200) === null) {
        right = jump = false;
        const off = b.x - (b.ground.x + b.ground.w * 0.6), drift = b.vx - b.ground.vx;
        left = drift > 20 && off > -30;
        right = off < -15 && drift < 90; // shuffle to the middle
      }
      if (ahead !== null && ahead < y - 14 && Math.abs(b.vx) < 260 && ahead > y - 150) jump = true;
      if (world.spikes.some((s) => s.x - b.x > 0 && s.x - b.x < 85)) jump = true;
      if (world.enemies.some((e) => !e.dead && Math.abs(e.y - y) < 70 && e.x - b.x > 0 && e.x - b.x < 130)) jump = true;
      if (world.springs.some((s) => s.rect.x - b.x > 0 && s.rect.x - b.x < 90)) jump = true;
      if (world.crates.some((c) => !c.locked && c.x - b.x > 0 && c.x - b.x < 60)) jump = false;
    } else {
      // Steer onto the mushroom and onto enemies rather than past them.
      const s = world.springs.find((p) => Math.abs(p.x - b.x) < 60 && y < p.y);
      if (s && b.vy > 0) { right = b.x < s.x - 8; left = b.x > s.x + 8; }
      // Aim for the middle of a moving or crumbling platform.
      const p = [...world.movers, ...world.crumbles].find(
        (q) => q !== from && q.phase !== 'gone' && b.x > q.x - 90 && b.x < q.x + q.w + 150 && y < q.y + 10);
      if (p && b.x > p.x + p.w * 0.3 && world.terrain.heightAt(b.x + 230) === null) {
        right = false;
        left = b.x > p.x + p.w / 2 || b.vx > (p.vx || 0);
      }
    }

    const jumpPressed = jump && held <= 0;
    if (jumpPressed) held = 0.3;
    held -= 1 / 120;
    return { left, right, jump: held > 0, jumpPressed };
  };
}

export const idle = { left: false, right: false, jump: false, jumpPressed: false };
