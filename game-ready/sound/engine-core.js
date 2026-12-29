// Simulated car engine, one sample at a time. No recordings: every exhaust pulse is calculated.
// Runs inside engine-worklet.js in the browser, and in Node for render.mjs and test.mjs.

// Cross-plane V8, firing order 1-8-7-2-6-5-4-3, one cylinder every 90 degrees.
// The four cylinders of one bank fire unevenly, and that makes the V8 burble.
// ENGINES: which bank fires, in order, evenly spread over two turns of the engine (720 degrees).
// 0 and 1 are the two banks with their own exhaust pipe. In-line engines have only one.
// uneven: how much the exhaust pipes differ in length, in seconds; more gives a rougher sound.
export const ENGINES = {
  v8: { name: 'V8', uneven: .00022, fire: [1, 0, 1, 0, 0, 1, 0, 1] },
  i4: { name: '4 cylinders', uneven: .00012, fire: [0, 0, 0, 0] },
  i6: { name: '6 cylinders in line', uneven: .00006, fire: [0, 0, 0, 0, 0, 0] },
  v12: { name: 'V12', uneven: .00003, fire: [0, 1, 0, 1, 0, 1, 0, 1, 0, 1, 0, 1] },
};

export const CARS = {
  // Black Hound: big slow V12 in a very heavy car. Deep, lazy to rev, enormous at full speed.
  suv: {
    engine: 'v12', idle: 500, fastIdle: 860, flare: 1350, redline: 4600, shift: 4250, starter: 165, crank: 1.5,
    spin: .42, lag: .17, lope: .13, pipe: 4.6, reflect: .42, damp: 480, muffle: [420, 1250], uneven: .07,
    drive: 1.7, body: 2.2, edge: 1.3, bass: [74, 7], bite: [165, 5], rasp: .34, gas: 330, blower: .02, intake: .05, ticks: .0012, gearWhine: 0,
    sub: .62, growl: .46, mass: .5, pops: .16, bangTone: .8, gain: 1.2, loud: 2.3, air2: .16, thud: .15,
    gears: [4.6, 3.0, 2.15, 1.65, 1.27, 1.0], final: 63, pull: 3.3, air: .00021, shiftTime: .34, soft: true,
  },
  // Race Car 23: six in line, race cam, one thick side pipe. Full and raspy, quick to rev.
  race23: {
    engine: 'i6', idle: 940, fastIdle: 1400, flare: 2300, redline: 8000, shift: 7650, starter: 225, crank: 1.05,
    spin: 1.35, lag: .04, lope: .2, pipe: 2.7, reflect: .34, damp: 650, muffle: [720, 2300], uneven: .06,
    drive: 1.75, body: 1.75, edge: 1.7, bass: [105, 6], bite: [330, 4.5], rasp: .42, gas: 520, ticks: .0015, blower: 0, intake: .09, gearWhine: .012,
    sub: .36, growl: .34, mass: .16, pops: .7, bangTone: 1, gain: 1.15, loud: 2.0, air2: .12, thud: 0,
    gears: [3.1, 2.15, 1.62, 1.28, 1.04], final: 113, pull: 14, air: .00062, shiftTime: .085, soft: false,
  },
};

const clamp = (x, a, b) => x < a ? a : x > b ? b : x;
const mix = (a, b, t) => a + (b - a) * t;

class Peak {                       // peaking filter: lifts one frequency region
  constructor(sr, f, db, q) {
    const A = 10 ** (db / 40), w = 2 * Math.PI * f / sr, al = Math.sin(w) / (2 * q), n = 1 + al / A;
    this.b0 = (1 + al * A) / n; this.b1 = this.a1 = -2 * Math.cos(w) / n;
    this.b2 = (1 - al * A) / n; this.a2 = (1 - al / A) / n; this.x1 = this.x2 = this.y1 = this.y2 = 0;
  }
  run(x) {
    const y = this.b0 * x + this.b1 * this.x1 + this.b2 * this.x2 - this.a1 * this.y1 - this.a2 * this.y2;
    this.x2 = this.x1; this.x1 = x; this.y2 = this.y1; this.y1 = y; return y;
  }
}

class Exhaust {                    // one bank: pipe with an open end, silencer, tail
  constructor(sr, c, long = 1) {
    this.sr = sr; this.c = c;
    this.line = new Float32Array(Math.round(2 * c.pipe * long / 540 * sr));   // hot gas: about 540 m/s
    this.i = 0; this.lp = this.m1 = this.m2 = this.dc = this.last = 0;
    this.kd = 1 - Math.exp(-2 * Math.PI * c.damp / sr);
    this.bass = new Peak(sr, c.bass[0], c.bass[1], .9); this.bite = new Peak(sr, c.bite[0], c.bite[1], .8);
  }
  run(x, km) {
    const back = this.line[this.i];
    this.lp += this.kd * (back - this.lp);
    const p = x - this.c.reflect * this.lp;            // the open end sends the wave back upside down
    this.line[this.i] = p; if (++this.i === this.line.length) this.i = 0;
    this.m1 += km * (p - this.m1); this.m2 += km * (this.m1 - this.m2);
    this.dc += .0052 * (this.m2 - this.dc);
    const y = this.m2 - this.dc, d = y - this.last; this.last = y;
    return this.bite.run(this.bass.run(this.c.body * y + this.c.edge * d));
  }
}

export class EngineSim {
  constructor(sampleRate, car = 'suv', seed = 1, engine) {
    if (!CARS[car]) throw new Error(`Unknown car: ${car}`);
    engine ??= CARS[car].engine;
    if (!ENGINES[engine]) throw new Error(`Unknown engine: ${engine}`);
    this.sr = sampleRate; this.c = CARS[car]; this.car = car; this.seed = seed >>> 0 || 1;
    const c = this.c, fire = ENGINES[engine].fire, even = Math.sqrt(8 / fire.length);
    this.step = 720 / fire.length; this.inline = !fire.includes(1);
    this.cyl = fire.map((bank, k) => ({ at: k * this.step, bank, late: (.0007 + ENGINES[engine].uneven * ((k * 5) % 7)) * sampleRate, age: 1e9, amp: 0, trim: even * (this.inline ? .75 : 1) * (1 + c.uneven * 2 * Math.sin(k * 2.4 + 2)) }));
    this.banks = [new Exhaust(sampleRate, c), new Exhaust(sampleRate, c, 1.045)];
    this.state = 'off'; this.time = 0; this.rpm = 0; this.angle = 0; this.throttle = 0; this.load = 0;
    this.warm = 0; this.heat = 0; this.cut = 0; this.fuel = 0; this.gear = 0; this.speed = 0; this.shifting = 0;
    this.remote = null; this.blow = 0; this.whine = 0; this.gearPhase = 0; this.drift = 0; this.hiss = 0; this.in1 = 0; this.in2 = 0;
    this.bangs = []; this.ease = 1; this.duck = 0; this.heart = false; this.thrill = 0; this.beatAt = 0; this.beatNo = 0; this.beatT = 9; this.beatPh = 0; this.open = 0; this.bn = this.bm = this.br = this.bs = 0; this.road = this.road2 = 0;
    this.echo = new Float32Array(Math.round(.19 * sampleRate)); this.ei = 0; this.el = 0; this.dl = this.dr = 0; this.env = 0;
    this.space = new Float32Array(Math.round(.09 * sampleRate)); this.si = 0; this.airL = this.airR = 0; this.starterLevel = 0; this.click = 0; this.clickPhase = 0; this.events = []; this.tick = 0; this.master = 0; this.mech = 0; this.gas1 = this.gas2 = 0; this.kGas = 1 - Math.exp(-2 * Math.PI * this.c.gas / sampleRate);
  }
  rand() { let s = this.seed; s ^= s << 13; s ^= s >>> 17; s ^= s << 5; this.seed = s >>> 0; return this.seed / 4294967296; }

  // Controls
  start(cold = this.warm < .3) {
    if (this.state !== 'off' && this.state !== 'stopping') return;
    this.state = 'cranking'; this.time = 0; this.cold = cold; if (cold) this.warm = 0;
    this.crankFor = cold ? this.c.crank : .55; this.click = 1;
    if (cold) this.events.push(['cold', 1]);                          // the Black Hound growls on this one
  }
  stop() { if (this.state !== 'off') { this.state = 'stopping'; this.remote = null; this.gear = 0; this.speed = 0; } }
  heartbeat(on) { this.heart = on; }
  setGear(g) { this.gear = clamp(g | 0, 0, this.c.gears.length); if (!this.gear) this.speed = 0; }
  flame(strength = 1) {            // deep boom, a breath of fire, then a few soft pops
    this.bang(1.15 * strength, 0); this.bang(.62 * strength, .085 + .03 * this.rand());
    for (let k = 0, t = .2; k < 4; k++) { t += .05 + .09 * this.rand(); this.bang((.3 - .05 * k) * strength * (.7 + .6 * this.rand()), t); }
    this.events.push(['flame', strength]);
  }
  bang(amp, wait) { if (this.bangs.length < 12) this.bangs.push({ amp, t: -wait, ph: 0, tone: this.c.bangTone * (.88 + .24 * this.rand()), size: Math.min(1, .35 + amp * .65) }); }

  // Slow part, about 750 times per second: throttle, speed, gears, starting and stopping
  control(dt) {
    const c = this.c; this.time += dt;
    const running = this.state === 'running';
    this.load += (this.throttle - this.load) * Math.min(1, dt / c.lag);
    this.ease += ((this.shifting > 0 && c.soft ? .35 : 1) - this.ease) * Math.min(1, dt / .07);
    if (this.cut > 0) this.cut -= dt;
    let fuel = 0;
    if (this.state === 'cranking') {
      const squeeze = Math.sin(this.angle * 2 * Math.PI / this.step), full = Math.min(1, this.time / .16);
      this.rpm += ((c.starter + 28 * squeeze) * full - this.rpm) * Math.min(1, dt / .03);
      this.starterLevel += ((this.time > .05 ? 1 : 0) - this.starterLevel) * Math.min(1, dt / .02);
      const left = this.crankFor - this.time;
      fuel = left < .32 && this.rand() < .5 ? .5 : 0;                  // a few coughs before it catches
      if (left <= 0) { this.state = 'running'; this.time = 0; this.kick = this.cold ? 1 : .6; if (this.cold) { this.bang(.6, 0); this.thrill = .45; } this.events.push(['running', 1]); }
    } else if (running) {
      this.starterLevel *= Math.exp(-dt / .05);
      this.warm = Math.min(1, this.warm + dt / 22);
      const idle = mix(c.fastIdle, c.idle, Math.sqrt(this.warm)) + this.drift;
      this.drift += (this.rand() - .5) * 30 * Math.sqrt(dt) * (1 + 3 * c.lope) - this.drift * dt * 2;
      const over = this.rpm > c.redline;
      if (over && this.cut <= 0) { this.cut = .055; if (this.rand() < c.pops * .6) this.pop(.8); }
      const cutNow = this.cut > 0 || (this.shifting > 0 && !c.soft);
      if (this.remote !== null) {                                      // the game decides the engine speed
        this.rpm += (Math.max(this.remote, c.idle * .7) - this.rpm) * Math.min(1, dt / .03);
      } else if (this.gear) this.driveCar(dt, cutNow);
      else {
        let pull = cutNow ? 0 : this.load * (1 - .35 * (this.rpm / c.redline) ** 3);
        if (this.kick > 0) { const goal = mix(c.idle, c.flare, this.kick); if (this.rpm < goal) pull = .55; else this.kick = 0; }
        const hold = clamp((idle - this.rpm) / 420, 0, .5);            // keeps it idling
        const drag = .05 + .17 * this.rpm / c.redline;
        this.rpm += (Math.max(pull, hold) - drag * (this.rpm > idle ? 1 : .3)) * c.spin * 9800 * dt;
      }
      this.rpm = Math.max(this.rpm, 260);
      fuel = cutNow ? 0 : 1;
      // Unburnt fuel after a lifted throttle: pops and flames
      const r = this.rpm / c.redline;
      if (this.load > .55) this.heat = Math.min(1, this.heat + dt * 1.6 * r);
      else {
        this.heat *= Math.exp(-dt / .75);
        if (this.load < .12 && r > .33 && this.rand() < dt * 22 * c.pops * this.heat * r) this.pop(.5 + this.heat * r);
      }
    } else {
      this.starterLevel *= Math.exp(-dt / .03); this.load *= Math.exp(-dt / .05);
      if (this.state === 'stopping') {
        this.rpm -= (520 + 1.5 * this.rpm) * dt * (this.rpm < 300 ? 1.8 : 1);
        if (this.rpm <= 12) { this.rpm = 0; this.state = 'off'; this.events.push(['off', 1]); }
      } else this.warm = Math.max(0, this.warm - dt / 240);
    }
    this.fuel = fuel;
    // Excitement: builds up while you push the car and fades slowly. It drives the heartbeat
    const push = running ? clamp(.55 * this.load + .75 * (this.rpm / c.redline - .25), 0, 1) : 0;
    this.thrill += (push - this.thrill) * Math.min(1, dt / (push > this.thrill ? 2.2 : 4));
    // The exhaust valves open when it is pushed hard: louder, brighter, angrier
    const wide = clamp((this.rpm / c.redline - .5) / .28, 0, 1) * this.load;
    this.open += (wide - this.open) * Math.min(1, dt / .09);
  }
  driveCar(dt, cutNow) {
    const c = this.c, ratio = c.gears[this.gear - 1] * c.final, r = this.rpm / c.redline;
    if (this.shifting > 0) this.shifting -= dt;
    const torque = cutNow ? 0 : this.load * this.ease * (.72 + .5 * r - .42 * r * r * r);
    this.speed += (torque * c.gears[this.gear - 1] * c.pull / 2.6 - c.air * this.speed * this.speed - (1 - this.load) * (.6 + 2.2 * r)) * dt;
    this.speed = Math.max(0, this.speed);
    const slip = this.gear === 1 && this.load > .1 ? c.redline * .42 * this.load : 0;   // clutch in first gear
    this.rpm += (Math.max(this.speed * ratio, slip, c.idle) - this.rpm) * Math.min(1, dt / (this.shifting > 0 ? c.shiftTime * .45 : .05));
    if (this.shifting <= 0) {
      const at = mix(.42, 1, this.load) * c.shift;
      if (this.rpm > at && this.gear < c.gears.length && this.load > .05) this.change(1);
      else if (this.gear > 1 && this.speed * ratio < c.redline * (.25 + .2 * (1 - this.load)) * (this.load > .8 ? 1.3 : 1)
        && this.speed * c.gears[this.gear - 2] * c.final < c.shift * .88) this.change(-1);
    }
  }
  change(d) {
    this.gear += d; this.shifting = this.c.shiftTime; this.events.push(['gear', this.gear]);
    if (this.load > .7 && this.rand() < this.c.pops) this.pop(1.1);
    if (this.c.thud && d > 0) this.bang(this.c.thud * (.4 + this.load), this.c.shiftTime * .8);   // the heavy gearbox takes hold
  }
  pop(s) {
    this.bang((.16 + .2 * this.rand()) * s, 0);
    if (s > .75 && this.rand() < .5) this.bang(.16 * s, .05 + .06 * this.rand());
    this.events.push(['flame', Math.min(1, s * .7)]);
  }

  process(L, R, n = L.length) {
    const c = this.c, sr = this.sr, TP = 2 * Math.PI;
    for (let s = 0; s < n; s++) {
      if (this.tick-- <= 0) { this.tick = 63; this.control(64 / sr); }
      const active = this.state !== 'off' || this.master > 1e-4;
      this.master += ((this.state === 'off' ? 0 : 1) - this.master) * (this.state === 'off' ? .0006 : .01);
      if (!active && !this.bangs.length && Math.abs(this.el) < 1e-6) { L[s] = R[s] = 0; continue; }
      const rpm = this.rpm, r = rpm / c.redline, load = this.fuel ? this.load * this.ease : 0;
      const before = this.angle; this.angle += rpm * 6 / sr;
      const tau = (.00045 + 1.15 / (rpm + 260)) * sr, noise = this.rand() * 2 - 1;
      // Gas noise: rough, but without hiss
      this.gas1 += this.kGas * (noise - this.gas1); this.gas2 += this.kGas * (this.gas1 - this.gas2); const gas = 3.2 * this.gas2;
      let e0 = 0, e1 = 0, flow = 0;
      for (const y of this.cyl) {
        if (y.at >= before && y.at < this.angle) {
          y.age = -y.late;
          const rough = c.lope * (1 - r) * (1 - r) * (1 - .7 * load) + (this.state === 'running' && this.warm < .4 ? .1 : 0) + .06;
          const fire = this.fuel ? (.40 + .60 * load) * (.72 + .5 * r) : .07;
          y.amp = fire * y.trim * Math.max(.05, 1 + rough * 2.4 * (this.rand() - .5));
          if (this.fuel && this.rand() < c.lope * .22 * (1 - load) * Math.max(0, 1 - 3 * r)) y.amp *= .2;   // missed beat at idle
        }
        if (++y.age > 0) {
          const a = y.age / tau;
          if (a < 11) {
            const p = y.amp * a * Math.exp(1 - a) * (1 + c.rasp * gas * (.35 + load));
            flow += p; if (y.bank) e1 += p; else e0 += p;
          }
        }
      }
      if (this.angle >= 720) this.angle -= 720;
      // Flames. They do not go through the pipe: a falling thump, a dull burst of gas and a low rumble
      let boom = 0, burst = 0, cut = 420, rum = 0;
      for (let k = this.bangs.length - 1; k >= 0; k--) {
        const b = this.bangs[k]; b.t += 1 / sr;
        if (b.t < 0) continue;
        const t = b.t, z = b.size;
        b.ph += b.tone * (74 + 150 * Math.exp(-t / .02)) / sr;
        boom += b.amp * Math.sin(TP * b.ph) * Math.exp(-t / (.035 + .075 * z)) * Math.min(1, t * 900);
        burst += b.amp * Math.exp(-t / (.012 + .03 * z)) * Math.min(1, t * 1600);
        rum += b.amp * z * z * Math.min(1, t / .02) * Math.exp(-t / .2);
        cut = Math.max(cut, b.tone * (420 + 2600 * Math.exp(-t / .022)));
        if (t > 1.4) this.bangs.splice(k, 1);
      }
      let fire = 0;
      if (this.bangs.length || this.el > 1e-6 || this.el < -1e-6) {
        const kb = 1 - Math.exp(-TP * cut / sr); this.bn += kb * (noise - this.bn); this.bm += kb * (this.bn - this.bm);
        this.br += .021 * (noise - this.br); this.bs += .021 * (this.br - this.bs);
        fire = Math.tanh(1.0 * boom + 3.4 * burst * this.bm * Math.sqrt(2200 / cut) + 4 * rum * this.bs);
        // The street answers: three dull echoes
        const E = this.echo, N = E.length, at = d => E[(this.ei - Math.round(d * sr) + N * 2) % N];
        this.el += .07 * (.34 * at(.061) + .26 * at(.107) + .2 * at(.173) - this.el);
        E[this.ei] = fire + .35 * this.el; this.ei = (this.ei + 1) % N; fire += this.el;
      }
      // Heartbeat: lub-dub, from 64 to 158 beats a minute
      let pulse = 0;
      if (this.heart && this.thrill > .06) {
        const every = 60 / (64 + 94 * this.thrill); this.beatAt += 1 / sr; this.beatT += 1 / sr;
        if (this.beatAt >= (this.beatNo ? every * .68 : every * .32)) { this.beatAt = 0; this.beatT = 0; this.beatPh = 0; this.beatNo ^= 1; }
        const t = this.beatT, big = this.beatNo ? 1 : .68; this.beatPh += (54 + 46 * Math.exp(-t / .018)) / sr;
        const thump = big * Math.exp(-t / .07) * Math.min(1, t * 260);
        pulse = Math.min(.62, .2 + .5 * this.thrill) * Math.min(1, (this.thrill - .06) * 8) * Math.tanh(2.2 * thump * Math.sin(TP * this.beatPh)) ;
        boom += .5 * this.thrill * thump;                                // the engine steps back on every beat
      }
      this.duck += (Math.min(.45, Math.abs(boom) * .6) - this.duck) * .004;
      // Growl: the whole engine breathes in slow beats, and a deep note under the exhaust
      const turn = TP * this.angle / 720, cyl = this.cyl.length, beat = Math.sin(turn * cyl / 4 + .4);
      const throb = (1 + .3 * this.open) * (1 + c.growl * (.25 + load + .5 * this.open) * beat); e0 *= throb; e1 *= throb;
      const sub = c.sub * (this.fuel ? .16 + load : 0) * (.55 + .6 * r) * Math.tanh(1.6 * (Math.sin(turn * cyl / 2) + .7 * beat));
      if (this.inline) e1 = e0;
      const km = 1 - Math.exp(-TP * mix(c.muffle[0], c.muffle[1], clamp(.75 * load + .35 * r, 0, 1)) * (1 + .7 * this.open) / sr);
      let a = this.banks[0].run(e0, km), b = this.banks[1].run(e1, km);
      // Intake roar: noise that breathes with the cylinders
      this.in1 += .085 * (noise - this.in1); this.in2 += .02 * (this.in1 - this.in2);
      const intake = c.intake * (this.in1 - this.in2) * load * (.3 + r) * (.5 + flow) * 2.2;
      // Supercharger: rotor whine, four lobes, belt ratio 2.4
      this.blow += rpm / 60 * 9.6 / sr; if (this.blow > 1e6) this.blow -= 1e6;
      const w = TP * (this.blow % 1), sc = c.blower * (.05 + load) * r ** 1.35 * (Math.sin(w) + .45 * Math.sin(2 * w + .6) + .16 * Math.sin(3 * w)) * (1 + .12 * this.in1);
      this.gearPhase = (this.gearPhase + this.speed * c.final * .0167 * 11 / sr) % 1;
      const gw = this.gear && this.remote === null ? c.gearWhine * Math.min(1, this.speed / 30) * (.4 + .6 * load) * (Math.sin(TP * this.gearPhase) + .4 * Math.sin(2 * TP * this.gearPhase)) : 0;
      // Valve gear and belts, mostly heard at idle
      this.mech += .35 * (noise - this.mech);
      const mech = (noise - this.mech) * c.ticks * (.4 + r) * (1 + Math.cos(TP * this.angle / this.step)) * (rpm > 60 ? 1 : 0);
      // Starter motor
      let st = 0;
      if (this.starterLevel > .001) {
        this.whine = (this.whine + rpm / 60 * 137 / sr) % 1;
        const u = TP * this.whine;
        st = this.starterLevel * .085 * (Math.sin(u) + .6 * Math.sin(2 * u + 1) + .4 * Math.sin(3 * u) + .25 * Math.sin(5 * u) + .7 * this.in1) * (1 - .35 * Math.sin(this.angle * 2 * Math.PI / this.step));
      }
      if (this.click > .0005) { st += this.click * .3 * (noise * .5 + Math.sin(this.clickPhase += .021)); this.click *= .9965; }
      // Weight: tyres and air at speed, a low roar you feel more than hear
      this.road += .016 * (noise - this.road); this.road2 += .016 * (this.road - this.road2);
      const v = Math.min(1, this.speed / 62), roll = c.mass * 5.5 * v * v * this.road2 * (1 + .3 * beat);
      const side = intake + sc + gw + mech + st + sub + roll, g = c.drive * (.9 + .5 * load);
      a = Math.tanh(g * a) / c.drive; b = Math.tanh(g * b) / c.drive;
      const out = this.master * c.gain * .62;
      let l = out * (1 - this.duck) * (a + .42 * b + side), q = out * (1 - this.duck) * (b + .42 * a + side);
      if (c.air2) {                                                      // open air around the car, soft and dull
        const E = this.space, N = E.length, at = d => E[(this.si - Math.round(d * sr) + N) % N];
        this.airL += .16 * (at(.031) + .8 * at(.053) + .6 * at(.083) - this.airL); this.airR += .16 * (at(.037) + .8 * at(.059) + .6 * at(.079) - this.airR);
        E[this.si] = .5 * (l + q); this.si = (this.si + 1) % N; l += c.air2 * this.airL; q += c.air2 * this.airR;
      }
      // Loudness: quiet parts come up, loud parts are held just below the limit
      const top = Math.max(Math.abs(l), Math.abs(q));
      this.env += (top - this.env) * (top > this.env ? .006 : .00012);
      const lift = c.loud > 1 ? c.loud / Math.max(1, c.loud * this.env / .8) ** .7 : 1;
      l = Math.tanh(lift * l + (c.loud > 1 ? .95 : .8) * fire + pulse); q = Math.tanh(lift * q + (c.loud > 1 ? .95 : .8) * fire + pulse);
      this.dl += .0035 * (l - this.dl); this.dr += .0035 * (q - this.dr);     // keep the speaker centred
      L[s] = clamp(.93 * (l - this.dl), -1, 1); R[s] = clamp(.93 * (q - this.dr), -1, 1);
    }
  }
}
