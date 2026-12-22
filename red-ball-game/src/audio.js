// All sound is synthesised, so there are no audio files to download.
const hz = (n) => 440 * 2 ** ((n - 69) / 12);

export class Audio {
  constructor(save) {
    this.save = save;
    this.ctx = null;
    this.scrape = 0;
  }

  /** Browsers only allow sound after a tap, so call this from input handlers. */
  unlock() {
    if (!this.ctx) {
      const AC = window.AudioContext || window.webkitAudioContext;
      if (!AC) return;
      try { this.ctx = new AC({ latencyHint: 'interactive' }); } catch { return; }
      const c = this.ctx;
      this.master = c.createDynamicsCompressor();
      this.master.connect(c.destination);
      this.sfx = c.createGain();
      this.sfx.gain.value = 0.55;
      this.sfx.connect(this.master);
      this.music = c.createGain();
      this.music.gain.value = 0;
      this.music.connect(this.master);
      this.noise = c.createBuffer(1, c.sampleRate, c.sampleRate);
      const d = this.noise.getChannelData(0);
      for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
      renderSong(c.sampleRate).then(({ buffer, start, end }) => {
        const src = c.createBufferSource();
        Object.assign(src, { buffer, loop: true, loopStart: start, loopEnd: end });
        src.connect(this.music);
        src.start();
        this.setMusic();
      }).catch(() => {});
    }
    if (this.ctx.state === 'suspended') this.ctx.resume().catch(() => {});
  }

  setMusic(ducked = this.ducked) {
    this.ducked = ducked;
    if (!this.ctx) return;
    const v = this.save.data.music ? (ducked ? 0.13 : 0.34) : 0;
    this.music.gain.setTargetAtTime(v, this.ctx.currentTime, 0.15);
  }

  suspend() {
    this.ctx?.suspend().catch(() => {});
  }

  #tone(type, from, to, dur, vol = 0.3, delay = 0) {
    const c = this.ctx, t = c.currentTime + delay;
    const o = c.createOscillator(), g = c.createGain();
    o.type = type;
    o.frequency.setValueAtTime(from, t);
    o.frequency.exponentialRampToValueAtTime(Math.max(20, to), t + dur);
    g.gain.setValueAtTime(0, t);
    g.gain.linearRampToValueAtTime(vol, t + 0.006);
    g.gain.exponentialRampToValueAtTime(0.001, t + dur);
    o.connect(g).connect(this.sfx);
    o.start(t);
    o.stop(t + dur + 0.02);
  }

  #hiss(freq, dur, vol = 0.3, type = 'lowpass') {
    const c = this.ctx, t = c.currentTime;
    const n = c.createBufferSource(), f = c.createBiquadFilter(), g = c.createGain();
    n.buffer = this.noise;
    f.type = type;
    f.frequency.setValueAtTime(freq, t);
    f.frequency.exponentialRampToValueAtTime(freq * 0.35, t + dur);
    g.gain.setValueAtTime(vol, t);
    g.gain.exponentialRampToValueAtTime(0.001, t + dur);
    n.connect(f).connect(g).connect(this.sfx);
    n.start(t, Math.random() * 0.5, dur + 0.05);
  }

  play(name, k = 1) {
    if (!this.ctx || !this.save.data.sfx || this.ctx.state !== 'running') return;
    const tone = (...a) => this.#tone(...a), hiss = (...a) => this.#hiss(...a);
    const run = (notes, gap, type = 'triangle', vol = 0.28) => notes.forEach((n, i) => tone(type, hz(n), hz(n), 0.24, vol, i * gap));
    switch (name) {
      case 'jump': tone('sine', 250, 560, 0.17, 0.35); tone('triangle', 380, 760, 0.1, 0.1); break;
      case 'land': tone('sine', 170, 65, 0.12, 0.4 * k); hiss(700, 0.08, 0.16 * k); break;
      case 'coin': { // pitch climbs while coins are collected in a run
        const n = 83 + Math.min(k, 9);
        tone('sine', hz(n), hz(n), 0.09, 0.2); tone('sine', hz(n + 5), hz(n + 5), 0.3, 0.2, 0.06); break;
      }
      case 'star': run([72, 76, 79, 84, 88], 0.07); break;
      case 'heart': run([76, 81, 85], 0.08, 'sine', 0.3); break;
      case 'checkpoint': run([67, 72, 76, 79], 0.08); break;
      case 'stomp': tone('square', 330, 70, 0.17, 0.2); hiss(1600, 0.12, 0.3); break;
      case 'spring': tone('sine', 170, 900, 0.32, 0.4); tone('triangle', 340, 1500, 0.24, 0.14); break;
      case 'die': tone('triangle', 620, 90, 0.42, 0.4); hiss(2600, 0.24, 0.35); break;
      case 'splash': hiss(3400, 0.5, 0.45); tone('sine', 420, 110, 0.28, 0.25); break;
      case 'thud': tone('sine', 120, 42, 0.24, 0.6); hiss(500, 0.15, 0.4); break;
      case 'click': tone('square', 700, 480, 0.05, 0.14); break;
      case 'gate': [0, 1, 2, 3, 4].forEach((i) => tone('sawtooth', 92, 70, 0.11, 0.13, i * 0.14)); run([72, 79], 0.12); break;
      case 'crumble': hiss(900, 0.4, 0.35); break;
      case 'scrape': hiss(420, 0.13, 0.2, 'bandpass'); break;
      case 'win': run([72, 76, 79, 84, 79, 84, 88], 0.11, 'triangle', 0.32); run([48, 55, 60], 0.33, 'sine', 0.3); break;
      case 'over': run([67, 63, 60, 55], 0.2, 'triangle', 0.32); break;
      case 'ui': tone('sine', 520, 720, 0.07, 0.25); break;
    }
  }
}

/** Renders a cheerful eight-bar tune once; playback is then a plain loop. */
async function renderSong(rate) {
  const beat = 60 / 118, bars = 8, len = bars * 4 * beat;
  const OAC = window.OfflineAudioContext || window.webkitOfflineAudioContext;
  const c = new OAC(1, Math.ceil(len * 2 * rate), rate);
  const out = c.createGain();
  out.gain.value = 0.6;
  out.connect(c.destination);

  const note = (t, n, dur, vol, type = 'sine') => {
    const o = c.createOscillator(), g = c.createGain();
    o.type = type;
    o.frequency.value = hz(n);
    g.gain.setValueAtTime(0, t);
    g.gain.linearRampToValueAtTime(vol, t + 0.005);
    g.gain.exponentialRampToValueAtTime(0.0008, t + dur);
    o.connect(g).connect(out);
    o.start(t);
    o.stop(t + dur);
  };
  const marimba = (t, n, vol) => {
    note(t, n, 0.5, vol);
    note(t, n + 24, 0.12, vol * 0.3);
  };
  const noise = c.createBuffer(1, rate * 0.1, rate);
  const d = noise.getChannelData(0);
  for (let i = 0; i < d.length; i++) d[i] = (Math.random() * 2 - 1) * (1 - i / d.length) ** 4;
  const shaker = (t, vol) => {
    const s = c.createBufferSource(), f = c.createBiquadFilter(), g = c.createGain();
    s.buffer = noise;
    f.type = 'highpass';
    f.frequency.value = 6500;
    g.gain.value = vol;
    s.connect(f).connect(g).connect(out);
    s.start(t);
  };

  const chords = [[48, 64, 67, 72], [45, 64, 69, 72], [41, 65, 69, 72], [43, 62, 67, 71], [48, 64, 67, 72], [40, 64, 67, 71], [41, 65, 69, 72], [43, 62, 65, 71]];
  // One entry per eighth note; 0 is a rest.
  const tune = [
    76, 0, 79, 76, 0, 72, 74, 76, 72, 0, 0, 69, 0, 72, 0, 0, 69, 0, 72, 74, 0, 76, 74, 72, 74, 0, 0, 71, 67, 0, 71, 74,
    76, 0, 79, 84, 0, 83, 79, 76, 79, 0, 0, 76, 0, 71, 0, 0, 72, 0, 69, 72, 0, 77, 76, 74, 71, 0, 74, 0, 79, 0, 0, 0,
  ];
  // Rendered twice; looping the second pass keeps note tails across the seam.
  for (let pass = 0; pass < 2; pass++) {
    const t0 = pass * len;
    tune.forEach((n, i) => n && marimba(t0 + (i * beat) / 2, n, 0.3));
    chords.forEach(([bass, ...tri], bar) => {
      const b = t0 + bar * 4 * beat;
      note(b, bass, 0.55, 0.42, 'triangle');
      note(b + 1.5 * beat, bass, 0.3, 0.28, 'triangle');
      note(b + 2 * beat, bass + 7, 0.5, 0.36, 'triangle');
      for (const off of [0.5, 1.5, 2.5, 3.5]) for (const n of tri) note(b + off * beat, n, 0.16, 0.075, 'triangle');
      for (let i = 0; i < 8; i++) shaker(b + (i * beat) / 2, i % 2 ? 0.16 : 0.07);
    });
  }
  return { buffer: await c.startRendering(), start: len, end: len * 2 };
}
