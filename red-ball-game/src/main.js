// Boots the game, runs the loop and connects the simulation to sound,
// particles and the interface.
import { STEP } from './config.js';
import { LEVELS } from './levels/index.js';
import { Audio } from './audio.js';
import { Camera } from './camera.js';
import { Input } from './input.js';
import { Particles } from './particles.js';
import { Renderer } from './render/renderer.js';
import { drawBall, drawShadow } from './render/sprites.js';
import { Save } from './storage.js';
import { UI } from './ui.js';
import { World } from './world.js';

const TITLE = { zoom: 1.3, x: 930, r: 88 };

const save = new Save();
const audio = new Audio(save);
const camera = new Camera();
const particles = new Particles();
const renderer = new Renderer(document.getElementById('game'));
const input = new Input(document.getElementById('pad'));
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
const isTouch = matchMedia('(any-pointer: coarse)').matches || navigator.maxTouchPoints > 0;

let world, levelIndex = 0;
let last = 0, acc = 0, freeze = 0, finished = false, dirty = true;
let combo = 0, comboT = 0, scrapeT = 0, dustT = 0;

// ---- screens ----------------------------------------------------------------

const ui = new UI(save, {
  tap() {
    audio.unlock();
    audio.play('ui');
  },
  sound: () => audio.setMusic(),
  play() {
    goFullscreen();
    // Carry on from the newest unlocked level.
    start(Math.min(save.data.unlocked, LEVELS.length) - 1);
  },
  start(i) {
    goFullscreen();
    start(i);
  },
  go(screen) {
    show(screen);
    if (screen === 'title') toTitle();
    else resize(); // leave the title's zoomed-in view
  },
  pause,
  resume,
  restart: () => start(levelIndex),
  next: () => start(Math.min(levelIndex + 1, LEVELS.length - 1)),
});

function show(screen) {
  ui.show(screen);
  input.enable(screen === 'play');
  audio.setMusic(screen === 'pause' || screen === 'over');
  dirty = true;
}

function load(i) {
  levelIndex = i;
  world = new World(LEVELS[i]);
  renderer.setWorld(world);
  camera.bounds(LEVELS[i]);
  particles.clear();
  acc = freeze = combo = 0;
  finished = false;
}

function toTitle() {
  load(0);
  world.stateT = 1;
  resize();
}

function start(i) {
  load(i);
  show('play');
  resize();
  camera.shake = 0;
  camera.snap(world.ball);
  ui.hud(world, levelIndex);
}

function pause() {
  if (ui.screen === 'play' && !finished) show('pause');
}

function resume() {
  if (ui.screen !== 'pause') return;
  show('play');
  last = performance.now();
}

function goFullscreen() {
  const root = document.documentElement;
  if (!isTouch || document.fullscreenElement || !root.requestFullscreen) return;
  root.requestFullscreen({ navigationUI: 'hide' })
    .then(() => screen.orientation?.lock?.('landscape'))
    .catch(() => {}); // not allowed here: the game plays fine without it
}

function resize() {
  const w = innerWidth, h = innerHeight;
  if (!w || !h) return;
  const onTitle = ui.screen === 'title';
  camera.resize(w, h);
  if (onTitle) camera.scale *= TITLE.zoom;
  renderer.resize(w, h, camera);
  if (onTitle) camera.resize(w, h);
  if (world && ui.screen !== 'title') camera.snap(world.ball);
  dirty = true;
}

// ---- events from the simulation ----------------------------------------------

const buzz = (ms) => {
  if (save.data.sfx && isTouch) navigator.vibrate?.(ms);
};

const REACT = {
  jump: (e) => { particles.dust(e.x, e.y, 5, 0.7); audio.play('jump'); },
  land(e) {
    const k = Math.min(1, e.impact / 900);
    particles.dust(e.x, e.y, 4 + Math.round(k * 6), 0.7 + k);
    audio.play('land', k);
  },
  coin(e) {
    particles.sparkle(e.x, e.y, '#fff0a0', 7);
    audio.play('coin', combo++);
    comboT = 0.7;
  },
  star(e) { particles.sparkle(e.x, e.y, '#ffd23f', 16); audio.play('star'); buzz(25); },
  heart(e) { particles.sparkle(e.x, e.y, '#ff8fb0', 12); audio.play('heart'); },
  checkpoint(e) { particles.sparkle(e.x, e.y, '#9cf06a', 12); audio.play('checkpoint'); },
  stomp(e) {
    particles.shards(e.x, e.y, ['#8d6be0', '#6547bd', '#ffd98a'], 10);
    particles.dust(e.x, e.y + 20, 8, 1.3);
    audio.play('stomp');
    camera.shake = 0.45; freeze = 0.045; buzz(20);
  },
  spring(e) { particles.sparkle(e.x, e.y, '#ffc4ea', 8); audio.play('spring'); buzz(15); },
  thud(e) { particles.dust(e.x, e.y, 12, 1.6); audio.play('thud'); camera.shake = 0.5; buzz(30); },
  click: () => audio.play('click'),
  gate: () => { audio.play('gate'); camera.shake = Math.max(camera.shake, 0.4); },
  crumble(e) { particles.dust(e.x, e.y + 14, 6); audio.play('crumble'); },
  crumbled: (e) => particles.shards(e.x, e.y, ['#b8b3c9', '#77718f'], 8),
  splash: (e) => { particles.splash(e.x, e.y); audio.play('splash'); },
  die(e) {
    if (e.cause === 'water') { particles.splash(e.x, world.waterAt(e.x)); audio.play('splash'); }
    else {
      particles.shards(e.x, e.y, ['#f5392f', '#ff7d63', '#c4152c', '#ffffff']);
      particles.sparkle(e.x, e.y, '#ffffff', 10);
      audio.play('die');
      freeze = 0.07;
    }
    camera.shake = 0.9; combo = 0; buzz([40, 30, 60]);
  },
  respawn(e) {
    camera.snap(world.ball);
    particles.clear();
    particles.sparkle(e.x, e.y, '#ffffff', 10);
  },
  gameover() { audio.play('over'); ui.over(world); show('over'); },
  win(e) { particles.confetti(e.x, e.y - 40); audio.play('win'); audio.setMusic(true); buzz([30, 40, 30, 40, 80]); },
};

function react() {
  for (const e of world.events.splice(0)) REACT[e.type]?.(e);
}

/** Small continuous effects: rolling dust and the scrape of a pushed crate. */
function ambience(dt) {
  const b = world.ball;
  comboT -= dt;
  if (comboT <= 0) combo = 0;
  dustT -= dt;
  scrapeT -= dt;
  if (b.grounded && Math.abs(b.vx) > 330 && dustT <= 0) {
    dustT = 0.09;
    particles.add({ x: b.x - Math.sign(b.vx) * 14, y: b.y + b.r - 3, vx: -b.vx * 0.12, vy: -26, drag: 3, r: 4, grow: 14, life: 0.32, color: '#fff3d6', fade: 0.5 });
  }
  if (b.pushing > 0 && scrapeT <= 0) {
    scrapeT = 0.13;
    audio.play('scrape');
    particles.dust(b.x + b.facing * 34, b.y + b.r, 2, 0.6);
  }
  if (world.state === 'won' && !finished) {
    if (world.stateT > 0.8 && world.stateT - dt <= 0.8) particles.confetti(world.goalX + 60, b.y - 60);
    if (world.stateT > 2.3) {
      finished = true;
      const newBest = save.finish(levelIndex, world.level.id, { stars: world.starMask, coins: world.coinCount, time: Math.round(world.time * 10) / 10 });
      ui.complete(world, levelIndex, newBest);
      show('complete');
    }
  }
}

// ---- loop ---------------------------------------------------------------------

function frame(now) {
  requestAnimationFrame(frame);
  const ms = now - last;
  last = now;
  const dt = Math.min(ms / 1000, 0.1);
  const screenName = ui.screen;

  if (screenName === 'title') return title(dt);
  if (screenName === 'play') {
    if (renderer.tooSlow(ms)) resize();
    if (freeze > 0) freeze -= dt;
    else acc += dt;
    if (acc >= STEP) {
      const keys = input.read();
      while (acc >= STEP) {
        world.step(STEP, keys);
        camera.step(STEP, world.ball);
        keys.jumpPressed = false;
        acc -= STEP;
      }
      react();
    }
    if (calm) camera.shake = 0;
    particles.step(dt);
    if (ui.screen === 'play') ambience(dt);
    ui.hud(world, levelIndex);
  } else if (particles.list.length) {
    particles.step(dt);
  } else if (!dirty) return; // menus over a still scene cost nothing
  dirty = false;
  renderer.draw(camera, particles, Math.min(1, acc / STEP));
}

/** Title scene: the hero, large, bouncing on a hilltop of the real level. */
function title(dt) {
  world.clock += dt; // scenery only: the level itself does not run here
  const tall = innerHeight > innerWidth;
  const vw = camera.w / TITLE.zoom, vh = camera.h / TITLE.zoom;
  const hill = world.terrain.heightAt(TITLE.x);
  const shot = { hideBall: true, x: TITLE.x - (tall ? 0 : vw * 0.27), y: hill - (tall ? vh * 0.13 : vh * 0.2) };
  renderer.draw(camera, particles, 1, shot);

  const t = world.clock, beat = (t % 1.5) / 1.5, up = beat < 0.5 ? Math.sin(beat * 2 * Math.PI) : 0;
  const squash = beat < 0.5 ? up * 0.07 : -Math.sin((beat - 0.5) * 14) * Math.exp(-(beat - 0.5) * 11) * 0.22;
  const hop = up * (calm ? 0 : 62);
  drawShadow(renderer.ctx, TITLE.x, hill + 4, TITLE.r * (0.95 - hop / 200), 0.28);
  drawBall(renderer.ctx, {
    x: TITLE.x, y: hill - TITLE.r + 4 - hop, r: TITLE.r, angle: Math.sin(t * 0.9) * 0.12, squash: calm ? 0 : squash,
    mood: up > 0.25 ? 'jump' : 'normal', look: tall ? Math.sin(t * 0.7) * 0.6 : -0.9, lookY: tall ? 0.7 : 0.15, blink: t % 3.3 < 0.13,
  });
}

// ---- browser events -------------------------------------------------------------

addEventListener('resize', resize);
addEventListener('orientationchange', () => setTimeout(resize, 200));
document.addEventListener('visibilitychange', () => {
  if (document.hidden) {
    pause();
    audio.suspend();
  } else if (audio.ctx) audio.unlock();
});
document.addEventListener('fullscreenchange', () => {
  if (!document.fullscreenElement) pause();
});
addEventListener('pointerup', () => audio.unlock());
addEventListener('touchstart', () => document.body.classList.add('touch'), { once: true, passive: true });
if (isTouch) document.body.classList.add('touch');

// Keep the browser from scrolling, zooming or opening menus over the game.
for (const type of ['contextmenu', 'gesturestart', 'dblclick', 'selectstart', 'dragstart']) {
  document.addEventListener(type, (e) => e.preventDefault());
}
document.addEventListener('touchmove', (e) => {
  if (!e.target.closest?.('.panel') || e.touches.length > 1) e.preventDefault();
}, { passive: false });

addEventListener('keydown', (e) => {
  if (e.repeat || e.ctrlKey || e.metaKey || e.altKey) return;
  audio.unlock();
  if (e.code === 'Escape' || e.code === 'KeyP') ui.screen === 'pause' ? resume() : pause();
  else if (e.code === 'KeyR' && ['play', 'pause', 'over', 'complete'].includes(ui.screen)) start(levelIndex);
  else if (e.code === 'KeyM') {
    const on = !(save.data.music || save.data.sfx);
    save.set('music', on);
    save.set('sfx', on);
    ui.syncToggles();
    audio.setMusic();
  } else if (e.code === 'Enter' && ui.screen !== 'play' && document.activeElement?.tagName !== 'BUTTON') ui.pressMain();
});

toTitle();
requestAnimationFrame((t) => {
  last = t;
  frame(t);
});

// Used by the browser tests: open the page with ?debug.
if (new URLSearchParams(location.search).has('debug')) {
  window.game = { get world() { return world; }, camera, renderer, save, audio, get screen() { return ui.screen; } };
}
