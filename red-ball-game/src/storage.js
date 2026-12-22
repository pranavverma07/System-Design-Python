// Progress and settings, kept in this browser. Survives storage being blocked.
const KEY = 'rollaway.save.v1';
const fresh = () => ({ unlocked: 1, levels: {}, music: true, sfx: true });

export class Save {
  constructor() {
    this.data = fresh();
    try {
      const saved = JSON.parse(localStorage.getItem(KEY));
      if (saved && typeof saved === 'object') Object.assign(this.data, saved);
    } catch { /* private mode or damaged data: start fresh */ }
    if (!this.data.levels || typeof this.data.levels !== 'object') this.data.levels = {};
  }

  write() {
    try {
      localStorage.setItem(KEY, JSON.stringify(this.data));
    } catch { /* still playable, just not remembered */ }
  }

  set(key, value) {
    this.data[key] = value;
    this.write();
  }

  level(id) {
    return this.data.levels[id] || { done: false, stars: 0, coins: 0, time: 0 };
  }

  /** Records a finish, keeping the best of each. Returns true on a new best time. */
  finish(index, id, { stars, coins, time }) {
    const old = this.level(id);
    const best = !old.done || time < old.time;
    this.data.levels[id] = {
      done: true,
      stars: old.stars | stars,
      coins: Math.max(old.coins, coins),
      time: best ? time : old.time,
    };
    this.data.unlocked = Math.max(this.data.unlocked, index + 2);
    this.write();
    return best && old.done;
  }
}
