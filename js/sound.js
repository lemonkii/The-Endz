// Everything you hear. Field recordings (sources in tools/blender/SOURCES.md) on two buses: your own footsteps, and the city behind them.
// Each loop file carries a quarter second of itself wrapped round both ends, so it loops exactly LEN seconds whatever padding the MP3 adds.
const LEN = { city: 48, roll_dry: 8, roll_wet: 8, petrol: 4.45, diesel: 4.45, babble: 25.5, river: 33.5, rain: 23.5, birds: 28.5, tube_air: 22, tube_run: 5.5, tube_clack: 11, bike_roll: 14 };
// the club's records: real tracks, all CC0 (who made them: SOURCES.md and the credits on the pause screen). Name, beats a minute, seconds in one loop
const TUNES = [['house', 127.99, 60.005], ['dnb', 143, 80.559], ['funkman', 130, 88.615], ['europop', 142, 60.845], ['dnb1', 160, 72], ['electro', 128, 90], ['sewer', 110, 69.818]];
const PASS = ['pass_d232', 'pass_d514', 'pass_d68', 'pass_h675'], PASSW = ['pass_w424', 'pass_w148'], DOG = ['dog0', 'dog1', 'dog2'];
const CHAT = { pub: 1, chips: .3, kebab: .3, barber: .3, records: .22, cabs: .15, club: .8, tube: .35 }; // how much talk there is in each kind of shop
const BIG = /^(bus|cab|van|lorry)/, clamp = (v, a, b) => Math.max(a, Math.min(b, v)), rnd = (a, b) => a + Math.random() * (b - a), pick = l => l[Math.floor(Math.random() * l.length)];

export class Sound {
  constructor(vol) {
    const C = this.ctx = new (window.AudioContext || window.webkitAudioContext)(); this.vol = vol; this.buf = {}; this.loops = {}; this.voices = []; this.t = 0; this.scan = 0; this.still = 0; this.off = false;
    const gain = (v, to) => { const g = C.createGain(); g.gain.value = v; g.connect(to); return g; };
    this.loud = 1.5; this.master = gain(this.loud, C.destination);
    this.stepBus = gain(vol.steps, this.master);
    const lim = this.lim = C.createDynamicsCompressor(); lim.threshold.value = -16; lim.knee.value = 8; lim.ratio.value = 6; lim.attack.value = .01; lim.release.value = .3; this.bg = gain(0, this.master); lim.connect(gain(.46, this.bg)); // several cars at once never swell over the top. The .46 takes back the boost browsers add after a compressor
    this.room = gain(1, lim); // talk and rain-free indoor sound
    this.tune = gain(.62, this.bg); // the club's music keeps clear of the limiter, so it does not push everything else down
    this.wall = C.createBiquadFilter(); this.wall.type = 'lowpass'; this.wall.frequency.value = 16000; this.wall.Q.value = .3; this.street = gain(1, this.wall); this.wall.connect(lim); // the street, heard through the shop front when you are inside
    this.next = { pass: rnd(4, 9), siren: rnd(35, 80), dog: rnd(25, 60) }; this.load();
  }
  async load() { // the ones you notice first come first; anything that fails is just missing
    const get = this.get = async n => { try { const r = await fetch(new URL(`../assets/sound/${n}.mp3`, import.meta.url)); if (!r.ok) throw new Error(r.status); this.buf[n] = await this.ctx.decodeAudioData(await r.arrayBuffer()); } catch (e) { (this.failed ||= []).push(n); console.warn('no sound: ' + n, e.message); } };
    for (const l of [['step_stone', 'step_grass', 'step_floor'], ['city', 'roll_dry', 'petrol', 'diesel'], ['tube_clack', 'babble', 'river', 'pass_d232', 'pass_d514'], ['rain', 'roll_wet', 'pass_d68', 'pass_h675'], ['siren', ...DOG, ...PASSW, 'birds', 'tube_air', 'tube_run', 'tube_stop', 'tube_go', 'bike_roll', 'bell']]) await Promise.all(l.map(get)); this.ready = true;
  }
  src(n, rate = 1) { const s = this.ctx.createBufferSource(); s.buffer = this.buf[n]; s.playbackRate.value = rate; if (LEN[n]) { s.loop = true; s.loopStart = .25; s.loopEnd = .25 + LEN[n]; } return s; }
  start(s, n) { s.start(0, LEN[n] ? .25 + Math.random() * LEN[n] * .98 : 0); return s; }
  // a loop that is there whenever it is wanted: level(name, gain, seconds to get there)
  level(n, v, tc = .6, bus = this.street, hz = 0) {
    let l = this.loops[n]; if (!l) { if (v < .001 || !this.buf[n]) return null; const C = this.ctx, g = C.createGain(), f = C.createBiquadFilter(), p = C.createStereoPanner(); g.gain.value = 0; f.type = 'lowpass'; f.frequency.value = hz || 16000; f.Q.value = .3; const s = this.src(n); s.connect(f).connect(g).connect(p).connect(bus); this.start(s, n); l = this.loops[n] = { s, g, f, p }; }
    const T = this.ctx.currentTime; l.g.gain.setTargetAtTime(v, T, tc); if (hz) l.f.frequency.setTargetAtTime(hz, T, tc);
    if (v < .001) { l.quiet = (l.quiet || 0) + 1; if (l.quiet > 80) { l.s.stop(); l.p.disconnect(); delete this.loops[n]; } } else l.quiet = 0; return l;
  }
  // how many beats of the club's tune have gone by; null when it is not playing
  beat() { const J = this.juke; if (!J || !J.now || this.off || this.ctx.state !== 'running') return null; const T = this.ctx.currentTime, d = J.next && T >= J.next.t ? J.next : J.now; return Math.max(0, T - d.t) * TUNES[d.i][1] / 60; }
  // the DJ: every record plays twice round, and the next one comes in on the bar where it ends. Only the one playing and the one after it are ever held in memory
  jukebox(K) {
    const C = this.ctx, T = C.currentTime; let J = this.juke; if (!J) { if (!K || K.v < .001) return; const f = C.createBiquadFilter(), g = C.createGain(); f.type = 'lowpass'; f.Q.value = .5; f.frequency.value = K.hz; g.gain.value = 0; f.connect(g).connect(this.tune); J = this.juke = { f, g, i: Math.floor(Math.random() * TUNES.length), now: null, next: null, quiet: 0 }; }
    J.g.gain.setTargetAtTime(K ? K.v : 0, T, .12); if (K) J.f.frequency.setTargetAtTime(K.hz, T, .12); const name = i => 'mus_' + TUNES[i][0], want = i => { const n = name(i); if (!this.buf[n] && !(this.asked ||= new Set()).has(n)) { this.asked.add(n); this.get(n).then(() => this.asked.delete(n)); } return this.buf[n]; };
    const play = (i, t) => { const s = C.createBufferSource(), L = TUNES[i][2]; s.buffer = this.buf[name(i)]; s.loop = true; s.loopStart = .25; s.loopEnd = .25 + L; s.connect(J.f); s.start(t, .25); return { i, t, s, L }; };
    if (!K) { if (++J.quiet > 80) { for (const d of [J.now, J.next]) if (d) { d.s.stop(); delete this.buf[name(d.i)]; } J.g.disconnect(); this.juke = null; } return; } J.quiet = 0;
    if (!J.now) { if (want(J.i)) J.now = play(J.i, T + .05); return; } if (J.next && T >= J.next.t + .1) { delete this.buf[name(J.now.i)]; J.now = J.next; J.next = null; }
    if (!J.next) { const n = (J.now.i + 1) % TUNES.length, gone = (T - J.now.t) / J.now.L; if (gone > 1.7 && want(n)) { const t = J.now.t + Math.max(2, Math.ceil(gone + .3 / J.now.L)) * J.now.L; J.next = play(n, t); J.now.s.stop(t); } }
  }
  // the doors are about to close
  pips() { const C = this.ctx, T = C.currentTime, g = C.createGain(); g.gain.value = 0; g.connect(this.room); const o = C.createOscillator(); o.type = 'triangle'; o.frequency.value = 1180; for (let i = 0; i < 5; i++) { g.gain.setValueAtTime(.07, T + i * .22); g.gain.setValueAtTime(0, T + i * .22 + .11); } o.connect(g); o.start(T); o.stop(T + 1.2); o.onended = () => g.disconnect(); }
  once(n, v, { hz = 16000, pan = 0, to = pan, rate = 1, bus = this.street } = {}) { if (!this.buf[n]) return; const C = this.ctx, T = C.currentTime, s = this.src(n, rate), g = C.createGain(), f = C.createBiquadFilter(), p = C.createStereoPanner(); g.gain.value = v; f.type = 'lowpass'; f.frequency.value = hz; f.Q.value = .3; p.pan.setValueAtTime(pan, T); p.pan.linearRampToValueAtTime(to, T + this.buf[n].duration / rate); s.connect(f).connect(g).connect(p).connect(bus); s.onended = () => p.disconnect(); s.start(); }
  // your own feet: real steps, six to a surface, one every .7 s in the file. Never the same one twice running, and no two quite alike
  step(kind, vol, pan, run) { const b = this.buf['step_' + kind]; if (!b) return; const C = this.ctx, T = C.currentTime, s = C.createBufferSource(), g = C.createGain(), f = C.createBiquadFilter(), p = C.createStereoPanner(); let i = Math.floor(Math.random() * 5); if (i >= this.lastStep) i++; this.lastStep = i;
    s.buffer = b; s.playbackRate.value = rnd(.92, 1.04) * (run ? 1.06 : 1); f.type = 'lowpass'; f.Q.value = .3; f.frequency.value = rnd(1500, 2600) * (run ? 1.3 : 1); g.gain.value = vol * (kind === 'grass' ? 1.45 : 1) * rnd(.78, 1.08); p.pan.value = pan; s.connect(f).connect(g).connect(p).connect(this.stepBus); s.onended = () => p.disconnect(); s.start(T, i * .7, .66); }
  // --- passing vehicles: a few voices follow whichever ones are loudest where you stand. Tyres and engine are separate, so a queue ticks over and a moving car hisses past
  voice() { const C = this.ctx, v = { c: null, d: 0 }; v.g = C.createGain(); v.g.gain.value = 0; v.f = C.createBiquadFilter(); v.f.type = 'lowpass'; v.f.Q.value = .3; v.p = C.createStereoPanner(); v.f.connect(v.g).connect(v.p).connect(this.street); return v; }
  take(v, c, d, wet) {
    const C = this.ctx, mk = (n, rate) => { const s = this.src(n, rate), g = C.createGain(); g.gain.value = 0; s.connect(g).connect(v.f); this.start(s, n); return { s, g, n }; }; v.c = c; v.d = d; v.big = BIG.test(c.name); v.own = v.big ? rnd(.82, .95) : c.name === 'moped' ? 1.75 : rnd(.92, 1.12); v.eng = mk(v.big ? 'diesel' : 'petrol', v.own); v.wet = wet; v.tyre = mk(wet && this.buf.roll_wet ? 'roll_wet' : 'roll_dry', rnd(.94, 1.06));
  }
  drop(v) { v.c = null; v.gone = .5; v.g.gain.setTargetAtTime(0, this.ctx.currentTime, .1); }
  cars(dt, E) {
    if (!this.buf.roll_dry || !this.buf.petrol || !this.buf.diesel) return; const T = this.ctx.currentTime, L = [];
    for (const c of E.cars) { if (c.out || !(c.lane || c.home?.path) || Math.abs(c.x - E.x) > 75 || Math.abs(c.z - E.z) > 75) continue; const d = Math.hypot(c.x - E.x, c.z - E.z, E.y - .8), near = Math.max(0, 1 - d / 75), a = near * near * (4 / (4 + d)); L.push([a * (.25 + Math.min(1, c.speed / 9)), c, d, a]); }
    L.sort((a, b) => b[0] - a[0]); const best = new Map(L.slice(0, 6).map(l => [l[1], l]));
    while (this.voices.length < 6) this.voices.push(this.voice());
    for (const v of this.voices) { if (v.gone > 0 && (v.gone -= dt) <= 0) { v.eng.s.stop(); v.tyre.s.stop(); v.eng = v.tyre = null; v.gone = 0; } if (v.c && !best.has(v.c)) this.drop(v); if (v.c) best.get(v.c).has = true; }
    for (const l of best.values()) { if (l.has) continue; const v = this.voices.find(v => !v.c && !v.gone); if (!v) break; this.take(v, l[1], l[2], E.rain); }
    for (const v of this.voices) { if (!v.c) continue; const [, c, d, a] = best.get(v.c), q = clamp(c.speed / 9, 0, 1.2), dop = 1 - clamp((d - v.d) / Math.max(dt, .02), -14, 14) / 343, side = ((c.x - E.x) * E.rx + (c.z - E.z) * E.rz) / Math.max(d, 3); v.d = d;
      v.g.gain.setTargetAtTime(a * 1.9, T, .12); v.p.pan.setTargetAtTime(clamp(side, -1, 1) * .8, T, .1); v.f.frequency.setTargetAtTime(clamp(9000 / (1 + d / 16), 900, 9000), T, .15);
      v.tyre.g.gain.setTargetAtTime(Math.pow(q, 1.3) * (v.big ? 1 : .85), T, .15); v.tyre.s.playbackRate.setTargetAtTime((.72 + .3 * q) * dop, T, .1); v.eng.g.gain.setTargetAtTime((v.big ? .42 : .15) + (v.big ? .3 : .14) * q, T, .2); v.eng.s.playbackRate.setTargetAtTime(v.own * (.62 + .5 * q) * dop, T, .25); }
  }
  // E: where you are and what is round you. x y z, rx rz (what is on your right), cars, people, train (distance), trainSide, rain, water (distance), day, room (kind of shop, or null), moving
  update(dt, E) {
    if (this.off || this.ctx.state !== 'running') return; const T = this.ctx.currentTime; this.t += dt; if ((this.scan += dt) < .06) return; dt = this.scan; this.scan = 0;
    this.still = E.moving ? 0 : this.still + dt; const inn = E.room ? 1 : 0, high = clamp((E.y - 5) / 18, 0, 1);
    this.bg.gain.setTargetAtTime(this.vol.city * (this.still < .35 ? .8 : 1), T, .5); // the city leans back a little while you walk
    const K = E.club; U = E.tube; this.street.gain.setTargetAtTime(U ? .03 : K && K.deep ? .34 * (1 - .92 * K.deep) : inn ? .34 : 1, T, .12); this.jukebox(K);
    { const sp = U ? U.v : 0, by = U ? U.riding ? 1 : clamp(1 - (U.d - 25) / 170, 0, 1) : 0; this.level('tube_air', U ? .42 : 0, .5, this.room); const r = this.level('tube_run', sp > .02 ? (U.riding ? .62 : .85) * Math.pow(sp, .8) * by * by : 0, .25, this.room, 700 + 5000 * sp * by); if (r) r.s.playbackRate.setTargetAtTime(.62 + .42 * sp, T, .2); const c = this.level('tube_clack', U && U.riding ? .5 * sp : 0, .3, this.room, 5200); if (c) c.s.playbackRate.setTargetAtTime(.55 + .5 * sp, T, .2);
      if (U) for (const q of U.cues.splice(0)) if (q === 'pips') this.pips(); else this.once('tube_' + q, U.riding ? .55 : .8, { bus: this.room, hz: U.riding ? 5200 : 12000 }); }
    { const b = this.level('bike_roll', E.bike > .4 ? clamp(E.bike / 9, .15, 1) * .55 : 0, .15, this.stepBus); if (b) b.s.playbackRate.setTargetAtTime(.7 + .5 * clamp(E.bike / 9, 0, 1.2), T, .15); } this.wall.frequency.setTargetAtTime(inn ? 520 : 16000, T, .1);
    this.level('city', .17 + .07 * high, 1.2); this.cars(dt, E);
    this.level('rain', E.rain ? .14 : 0, 1); this.level('birds', E.day ? .16 : 0, 1.5);
    this.level('river', E.water < 70 ? .19 * (1 - E.water / 70) ** 2 : 0, .8);
    const near = clamp(1 - E.train / 190, 0, 1), tr = E.tube ? null : this.level('tube_clack', near * near * .9, .5, this.street, 500 + 4500 * near * near); if (tr) tr.p.pan.setTargetAtTime(clamp(E.trainSide || 0, -1, 1) * .7, T, .3);
    let folk = 0; if (!inn) for (const p of E.people) { const o = p.pos; if (!o || p.out || p.visible === false || Math.abs(o.x - E.x) > 16 || Math.abs(o.z - E.z) > 16 || Math.abs(o.y - E.y) > 4) continue; folk += Math.max(0, 1 - Math.hypot(o.x - E.x, o.z - E.z) / 16); }
    this.level('babble', inn ? .20 * (CHAT[E.room.replace(/\d$/, '')] || 0) : .16 * clamp((folk - 2.2) / 5, 0, 1), .5, this.room); // a crowd talks, two passers-by do not
    const N = this.next; if ((N.pass -= dt) < 0) { const s = pick([-1, 1]); this.once(pick(E.rain ? PASSW : PASS), rnd(.09, .18), { hz: rnd(500, 1300), pan: -.8 * s, to: .8 * s, rate: rnd(.9, 1.08) }); N.pass = rnd(9, 24); }
    if ((N.siren -= dt) < 0) { const s = pick([-1, 1]); this.once('siren', rnd(.05, .10), { hz: rnd(900, 1800), pan: -.7 * s, to: .5 * s, rate: rnd(.96, 1.04) }); N.siren = rnd(80, 190); }
    if ((N.dog -= dt) < 0) { const p = rnd(-.8, .8), v = rnd(.05, .11), hz = rnd(900, 2000), r = rnd(.9, 1.1), k = 1 + Math.floor(Math.random() * 3); for (let i = 0; i < k; i++) setTimeout(() => { if (!this.off && this.ctx.state === 'running') this.once(pick(DOG), v, { hz, pan: p, rate: r }); }, i * rnd(520, 800)); N.dog = rnd(50, 140); }
  }
  setVol(k, v) { this.vol[k] = v; if (k === 'steps') this.stepBus.gain.setTargetAtTime(v, this.ctx.currentTime, .03); else if (!this.off) this.bg.gain.setTargetAtTime(v, this.ctx.currentTime, .05); }
  // paused, in the menu, or the tab is hidden
  hush(on) { this.off = on; clearTimeout(this.wait); const C = this.ctx; if (on) { this.master.gain.setTargetAtTime(0, C.currentTime, .08); this.wait = setTimeout(() => { if (this.off) C.suspend(); }, 450); } else { C.resume(); this.master.gain.setTargetAtTime(this.loud, C.currentTime, .15); } }
}
