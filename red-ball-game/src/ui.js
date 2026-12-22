// The HTML around the canvas: menus, HUD and results.
import { LIVES } from './config.js';
import { LEVELS } from './levels/index.js';
import { World } from './world.js';
import { Renderer } from './render/renderer.js';
import { drawBall } from './render/sprites.js';

const $ = (id) => document.getElementById(id);
const icon = (name, on) => `<svg class="${on}"><use href="#i-${name}"/></svg>`;
const starRow = (mask, n) => Array.from({ length: n }, (_, i) => icon('star', mask & (1 << i) ? 'got' : '')).join('');

export function clockText(s) {
  const m = Math.floor(s / 60);
  return `${m}:${(s - m * 60).toFixed(1).padStart(4, '0')}`;
}

export class UI {
  constructor(save, actions) {
    this.save = save;
    this.previews = new Map();
    const on = (el, fn) => el.addEventListener('click', () => {
      el.blur(); // so Space keeps meaning "jump"
      actions.tap();
      fn();
    });
    on($('btn-play'), actions.play);
    on($('btn-levels'), () => actions.go('levels'));
    on($('btn-pause'), actions.pause);
    on($('btn-resume'), actions.resume);
    on($('btn-next'), actions.next);
    document.querySelectorAll('[data-act-restart]').forEach((b) => on(b, actions.restart));
    document.querySelectorAll('[data-go]').forEach((b) => on(b, () => actions.go(b.dataset.go)));
    this.toggles = document.querySelectorAll('[data-toggle]');
    this.toggles.forEach((b) => on(b, () => {
      save.set(b.dataset.toggle, !save.data[b.dataset.toggle]);
      this.syncToggles();
      actions.sound();
    }));
    this.syncToggles();
    this.onLevel = (i) => {
      actions.tap();
      actions.start(i);
    };
  }

  syncToggles() {
    this.toggles.forEach((b) => {
      const on = this.save.data[b.dataset.toggle];
      b.classList.toggle('off', !on);
      b.setAttribute('aria-pressed', on);
    });
  }

  show(screen) {
    document.body.dataset.screen = screen;
    if (screen === 'levels') this.#levels();
  }

  get screen() {
    return document.body.dataset.screen;
  }

  /** The highlighted button of the open screen, for the Enter key. */
  pressMain() {
    document.querySelector(`#${this.screen} .btn.main:not([hidden]), #${this.screen} .card`)?.click();
  }

  #levels() {
    $('level-list').replaceChildren(...LEVELS.map((level, i) => {
      const got = this.save.level(level.id), open = i < this.save.data.unlocked;
      const card = document.createElement('button');
      card.className = 'card';
      card.disabled = !open;
      card.append(this.#preview(level));
      const text = document.createElement('div');
      text.innerHTML = `<strong>${i + 1}. ${level.name}</strong><div><span class="stars">${starRow(got.stars, level.stars.length)}</span></div>
        <small>${!open ? 'Finish the level before to unlock' : got.done ? `${got.coins}/${level.coins.length} coins, best ${clockText(got.time)}` : 'Not finished yet'}</small>`;
      card.append(text);
      card.addEventListener('click', () => this.onLevel(i));
      return card;
    }));
  }

  /** A real picture of the level, drawn by the game's own renderer. */
  #preview(level) {
    if (!this.previews.has(level.id)) {
      const c = document.createElement('canvas');
      const r = new Renderer(c), w = new World(level);
      const cam = { scale: 0.4, shake: 0 };
      r.resize(270, 130, cam);
      r.setWorld(w);
      w.stateT = w.clock = 1;
      const x = level.start.x + 760;
      w.ball.x = w.ball.px = x + 40;
      w.ball.y = w.ball.py = w.terrain.heightAt(x + 40) - w.ball.r;
      r.draw(cam, { draw() {} }, 1, { x, y: -95 });
      this.previews.set(level.id, c);
    }
    return this.previews.get(level.id);
  }

  hud(world, index) {
    const key = `${index}|${world.lives}|${world.coinCount}|${world.starMask}`;
    if (key === this.hudKey) return;
    this.hudKey = key;
    $('hud-level').textContent = `Level ${index + 1}`;
    $('hud-lives').innerHTML = Array.from({ length: Math.max(LIVES, world.lives) }, (_, i) => icon('heart', i < world.lives ? '' : 'lost')).join('');
    $('hud-stars').className = 'stars';
    $('hud-stars').innerHTML = starRow(world.starMask, world.stars.length);
    const coins = $('hud-coins');
    if (coins.textContent !== String(world.coinCount)) {
      coins.textContent = world.coinCount;
      coins.classList.remove('bump');
      void coins.offsetWidth;
      coins.classList.add('bump');
    }
  }

  complete(world, index, newBest) {
    const best = this.save.level(world.level.id);
    const row = $('done-stars');
    row.className = 'stars';
    row.innerHTML = starRow(world.starMask, world.stars.length);
    row.querySelectorAll('.got').forEach((s, i) => { s.style.animationDelay = `${0.25 + i * 0.22}s`; });
    $('done-coins').textContent = `${world.coinCount}/${world.coins.length}`;
    $('done-time').textContent = clockText(world.time);
    $('done-best').textContent = clockText(best.time);
    const last = index + 1 >= LEVELS.length;
    $('btn-next').hidden = last;
    $('btn-next').style.display = last ? 'none' : '';
    document.querySelector('#complete [data-act-restart]').classList.toggle('main', last);
    const missing = world.stars.length - [0, 1, 2, 3].filter((i) => world.starMask & (1 << i)).length;
    $('done-note').textContent = newBest ? 'New best time!'
      : missing ? `${missing} hidden star${missing > 1 ? 's' : ''} still to find.` : 'Every star found!';
    this.show('complete');
  }

  over(world) {
    const pct = Math.round(Math.min(1, Math.max(0, world.spawn.x / world.goalX)) * 100);
    $('over-text').textContent = pct > 5 ? `You made it ${pct}% of the way.` : 'The flag is waiting. Have another go!';
    const c = $('over-ball').getContext('2d');
    c.clearRect(0, 0, 240, 200);
    drawBall(c, { x: 120, y: 105, r: 84, angle: 0.25, mood: 'scared', look: 0, lookY: 1 });
    this.show('over');
  }
}
