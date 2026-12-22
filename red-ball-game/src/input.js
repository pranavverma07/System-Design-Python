// Turns touches and keys into one { left, right, jump, jumpPressed } object.
const KEYS = {
  ArrowLeft: 'left', KeyA: 'left',
  ArrowRight: 'right', KeyD: 'right',
  ArrowUp: 'jump', KeyW: 'jump', Space: 'jump',
};

export class Input {
  /**
   * `pad` is a full-screen layer. Touch zones are far larger than the drawn
   * buttons: the left half steers (split between the two arrows), and anywhere
   * on the right half jumps, so thumbs never need to be precise.
   */
  constructor(pad) {
    this.pad = pad;
    this.buttons = {
      left: pad.querySelector('[data-act=left]'),
      right: pad.querySelector('[data-act=right]'),
      jump: pad.querySelector('[data-act=jump]'),
    };
    this.keys = new Set();
    this.touches = new Map();
    this.enabled = false;
    this.pressed = false;
    this.state = { left: false, right: false, jump: false, jumpPressed: false };

    addEventListener('keydown', (e) => {
      const act = KEYS[e.code];
      if (!act || !this.enabled) return;
      e.preventDefault();
      if (!e.repeat && act === 'jump') this.pressed = true;
      this.keys.add(e.code);
    });
    addEventListener('keyup', (e) => this.keys.delete(e.code));
    addEventListener('blur', () => this.clear());

    const track = (e) => {
      if (!this.enabled) return;
      e.preventDefault();
      const act = this.#zone(e.clientX);
      const before = this.touches.get(e.pointerId);
      // A thumb may slide between the arrows, but never turns into a jump.
      const next = before === 'jump' || (before && act === 'jump') ? before : act;
      this.touches.set(e.pointerId, next);
      if (!before && next === 'jump') this.pressed = true;
      this.#paint();
    };
    pad.addEventListener('pointerdown', (e) => {
      if (e.pointerType === 'mouse' && e.button !== 0) return;
      track(e);
    });
    addEventListener('pointermove', (e) => this.touches.has(e.pointerId) && track(e), { passive: false });
    for (const type of ['pointerup', 'pointercancel']) {
      addEventListener(type, (e) => {
        this.touches.delete(e.pointerId);
        this.#paint();
      });
    }
  }

  #zone(x) {
    if (x > innerWidth * 0.52) return 'jump';
    const l = this.buttons.left.getBoundingClientRect(), r = this.buttons.right.getBoundingClientRect();
    return x < (l.right + r.left) / 2 ? 'left' : 'right';
  }

  #paint() {
    const on = new Set(this.touches.values());
    for (const [act, el] of Object.entries(this.buttons)) el.classList.toggle('on', on.has(act));
  }

  clear() {
    this.keys.clear();
    this.touches.clear();
    this.pressed = false;
    this.#paint();
  }

  enable(on) {
    this.enabled = on;
    this.clear();
  }

  /** Reads the current state; a jump press is reported exactly once. */
  read() {
    const has = (act) => {
      for (const v of this.touches.values()) if (v === act) return true;
      for (const k of this.keys) if (KEYS[k] === act) return true;
      return false;
    };
    const s = this.state;
    s.left = has('left');
    s.right = has('right');
    // A tap shorter than one frame still counts as held for that frame.
    s.jump = has('jump') || this.pressed;
    s.jumpPressed = this.pressed;
    this.pressed = false;
    return s;
  }
}
