import { VIEW } from './config.js';
import { clamp, lerp } from './physics.js';

/** Smooth follow camera. x, y is the world point at the centre of the view. */
export class Camera {
  constructor() {
    this.x = this.y = this.px = this.py = 0;
    this.look = 0;
    this.shake = 0;
    this.groundY = 0;
    this.resize(1, 1);
  }

  resize(cssW, cssH) {
    this.scale = Math.min(cssH / VIEW.minH, cssW / VIEW.minW);
    this.w = cssW / this.scale;
    this.h = cssH / this.scale;
  }

  bounds(level) {
    const lastIsland = level.islands.at(-1);
    this.min = level.start.x - 330;
    this.max = lastIsland.at(-1)[0];
  }

  /** Keeps the ball a little below the middle, clear of the touch buttons. */
  #targetY() {
    return this.groundY - this.h * 0.11;
  }

  snap(ball) {
    this.look = 90 * ball.facing;
    this.groundY = ball.y;
    this.x = this.px = this.#clampX(ball.x + this.look);
    this.y = this.py = this.#targetY();
  }

  #clampX(x) {
    return clamp(x, this.min + this.w / 2, this.max - this.w / 2);
  }

  step(dt, ball) {
    this.px = this.x;
    this.py = this.y;
    const speed = clamp(ball.vx / 440, -1, 1);
    this.look = lerp(this.look, speed * 150 + ball.facing * 40, 1 - Math.exp(-2.6 * dt));
    this.x = lerp(this.x, this.#clampX(ball.x + this.look), 1 - Math.exp(-9 * dt));

    // Only chase vertically when standing somewhere new or leaving a comfort band.
    if (ball.grounded) this.groundY = ball.y;
    else if (ball.y > this.groundY) this.groundY = Math.min(ball.y, 120);
    else if (ball.y < this.groundY - 190) this.groundY = ball.y + 190;
    this.y = lerp(this.y, this.#targetY(), 1 - Math.exp(-5.5 * dt));
    this.shake = Math.max(0, this.shake - dt * 2.4);
  }
}
