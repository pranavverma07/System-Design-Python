// Every number that affects how the game feels lives here.
// Units: world units (1 unit = 1px at scale 1) and seconds.

export const STEP = 1 / 120; // fixed physics step

export const BALL = {
  r: 26,
  maxSpeed: 440,
  accel: 2500, // speeding up on the ground
  turnAccel: 4600, // reversing direction on the ground
  brake: 1700, // no input: rolls about one ball-width, then stops
  overspeedDrag: 700, // bleeding off extra speed gained downhill
  topSpeed: 560, // never faster than this, even downhill
  airAccel: 2100,
  airBrake: 700,
  gravity: 2250,
  fallGravity: 1.28, // multiplier while falling: snappy, not floaty
  slopeGravity: 0.42, // share of gravity that acts along a slope
  maxFall: 1150,
  jump: 840,
  jumpCut: 0.45, // releasing jump early keeps this share of upward speed
  coyote: 0.09, // may still jump this long after leaving a ledge
  buffer: 0.13, // a jump pressed this early still counts on landing
  bounce: 0.2,
  bounceMin: 420,
  pushSpeed: 215,
};

export const STOMP = { bounce: 560, held: 840 };
export const SPRING = 1270;
export const LIVES = 3;
export const DEATH_TIME = 1.05;
export const CRATE = 72;

export const VIEW = { minW: 640, minH: 620 }; // world units always visible
