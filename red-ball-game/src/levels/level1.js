// Level 1: Sunny Hollow. y = 0 is the main ground line; up is negative.
// A ball jumps about 155 units high and 330 far at full speed.

const row = (x, y, n, gap = 56) => Array.from({ length: n }, (_, i) => [x + i * gap, y]);
const arc = (x, y, n, gap, rise) =>
  Array.from({ length: n }, (_, i) => [
    x + i * gap,
    y - rise * Math.sin((Math.PI * i) / (n - 1)),
  ]);

export default {
  id: 'sunny-hollow',
  name: 'Sunny Hollow',
  start: { x: 130, y: -26 },
  water: 118, // falling in is fatal
  pools: [{ x0: 5640, x1: 6330, y: -112 }], // water held higher between two cliffs
  bottom: 1400,
  goal: { x: 9460 },

  islands: [
    // Rolling hill, then two steps that teach the jump.
    [[-1400, -430], [-60, -430], [-60, 0], [640, 0], [930, -105], [1230, 0], [1420, 0],
      [1420, -75], [1660, -75], [1660, -150], [1880, -150], [2180, 0], [2350, 0]],
    // First enemy and the high planks.
    [[2490, 0], [3260, 0], [3430, -30], [3540, -30]],
    // Spikes, then a bounce mushroom up the cliff.
    [[4080, -30], [4180, -30], [4320, 0], [5190, 0], [5190, -230], [5640, -230]],
    // Long downhill into the crate puzzle and the tower gate.
    [[6330, -230], [6780, -230], [7220, 0], [7800, 0], [7800, 72], [7886, 72], [7886, 0], [8570, 0]],
    // Home stretch.
    [[9130, 0], [9250, 0], [9370, -30], [10830, -30]],
  ],
  notches: [[7800, 7886]], // drawn as stone, no grass

  rects: [{ x: 8020, y: -760, w: 120, h: 612, look: 'tower' }],
  gates: [{ x: 8054, y: -150, w: 52, h: 150, id: 'tower' }],
  plates: [{ x: 7800, w: 86, y: 72, opens: 'tower' }],
  crates: [{ x: 7360, y: -72, minX: 7330 }],

  planks: [
    { x: 2850, y: -125, w: 170 },
    { x: 3075, y: -245, w: 150 },
    { x: 4770, y: -315, w: 150 },
    { x: 7500, y: -205, w: 150 },
  ],
  movers: [
    { x: 5690, y: -230, w: 160, toX: 6120, toY: -230, time: 3.1 },
  ],
  crumbles: [
    { x: 8660, y: -20, w: 150 },
    { x: 8890, y: -50, w: 170 },
  ],
  bridges: [{ x0: 3540, x1: 4080, y: -30 }],
  springs: [{ x: 5140, y: 0 }],

  spikes: [
    { x: 4460, w: 84 },
    { x: 4840, w: 105 },
  ],

  enemies: [
    { x: 2960, min: 2780, max: 3130, speed: 75 },
    { x: 6620, min: 6440, max: 6760, speed: 95 },
    { x: 8330, min: 8240, max: 8440, speed: 80 },
    { x: 9290, min: 9200, max: 9340, speed: 70 },
  ],

  checkpoints: [{ x: 3330 }, { x: 5330 }, { x: 7270 }, { x: 8190 }],

  coins: [
    ...row(380, -34, 4),
    ...arc(760, -80, 7, 57, 72),
    [1540, -150], [1770, -225],
    ...arc(2310, -70, 5, 55, 75),
    [2900, -165], [2965, -165],
    ...row(3620, -40, 7, 63),
    ...arc(4430, -70, 4, 48, 75),
    ...arc(4800, -80, 5, 46, 75),
    [5130, -190], [5130, -260], [5130, -330],
    ...row(5420, -266, 3),
    ...arc(5740, -300, 6, 100, 45),
    [6860, -250], [6930, -206], [7000, -150], [7070, -96], [7140, -54],
    [8735, -90], [8855, -150], [8970, -120], [9090, -110],
    [9340, -80],
  ],
  stars: [[3150, -300], [4845, -370], [7575, -260]],
  hearts: [[5560, -270]],

  signs: [
    { x: 300, icon: 'move' },
    { x: 1330, icon: 'jump' },
    { x: 2620, icon: 'stomp' },
    { x: 7490, icon: 'push' },
  ],

  trees: [
    [-330, 'pine', 1.2], [-190, 'round', 1.1], [-520, 'round', 1.3], [30, 'round', 1.25], [540, 'birch', 1], [1010, 'round', 0.8],
    [1300, 'pine', 0.9], [1780, 'birch', 0.95], [2080, 'pine', 1.15], [2215, 'round', 0.95], [2545, 'birch', 1.1],
    [2745, 'pine', 1.2], [3200, 'round', 1.15], [3480, 'birch', 0.9], [4150, 'pine', 1.05], [4390, 'round', 0.9],
    [4640, 'birch', 1], [4940, 'pine', 1.2], [5250, 'round', 1.1], [5470, 'pine', 0.9], [5600, 'birch', 0.9],
    [6380, 'round', 1.15], [6560, 'pine', 1], [6790, 'birch', 1], [7010, 'round', 0.9], [7230, 'pine', 1.25],
    [7650, 'round', 1.05], [7960, 'pine', 0.9], [8250, 'round', 1], [8550, 'birch', 0.9],
    [9170, 'pine', 1.1], [9320, 'round', 0.85], [9630, 'round', 1.3], [9770, 'pine', 1.2], [9930, 'birch', 1.1], [10090, 'round', 1.2], [10290, 'pine', 1.3], [10470, 'round', 1.2],
  ],
};
