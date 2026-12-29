// All sounds of one car, for the browser and ThreeJS.
//
//   import { CarSound } from './sound/car-sound.js';
//   const ctx = new AudioContext();                    // after a click: browsers need one before any sound
//   const sound = await CarSound.create(ctx, 'suv');   // or 'race23'
//   CarSound.create(ctx, 'suv', 'v8')                 // another engine: 'v8', 'i4', 'i6', 'v12'. Normal: suv v12, race23 i6
//   sound.output.connect(ctx.destination);
//
// In ThreeJS, so it comes from the car:
//   const listener = new THREE.AudioListener(); camera.add(listener);
//   const sound = await CarSound.create(listener.context, 'race23');
//   const speaker = new THREE.PositionalAudio(listener); speaker.setNodeSource(sound.output); car.add(speaker);
//
//   sound.start();  sound.stop();             // cold start the first time, a short start when warm
//   sound.throttle(0..1);                     // engine revs by itself, in neutral
//   sound.gear(1);                            // drives by itself with throttle(), changes gear alone; gear(0) = neutral
//   sound.rpm(4200); sound.throttle(.8);      // or: your game decides the engine speed; rpm(null) = by itself again
//   sound.flame();                            // bang from the exhaust
//   sound.heartbeat(false);                   // the pounding heart under hard driving, on by default
//   sound.horn(true / false);  sound.indicator(true / false);
//   sound.play('hound' | 'door_open' | 'door_shut' | 'lock' | 'gear_lever');
//   sound.on('flame', strength => ...);       // show the flame: also fired by pops when you lift the throttle
//   sound.state                               // { rpm, gear, speed (km/h), state }
import { makeEffect, EFFECTS } from './effects.js';

const loaded = new WeakMap();

export class CarSound {
  static async create(ctx, car = 'suv', engine) {
    if (!loaded.has(ctx)) loaded.set(ctx, ctx.audioWorklet.addModule(new URL('./engine-worklet.js', import.meta.url)));
    await loaded.get(ctx);
    return new CarSound(ctx, car, engine);
  }
  constructor(ctx, car, engine) {
    this.ctx = ctx; this.car = car; this.state = { rpm: 0, gear: 0, speed: 0, state: 'off' };
    this.output = ctx.createGain(); this.bus = ctx.createGain();
    // Holds engine, hound and horn together below the limit, so they can all be loud without crackling
    const hold = ctx.createDynamicsCompressor(); hold.threshold.value = -5; hold.knee.value = 4; hold.ratio.value = 20; hold.attack.value = .003; hold.release.value = .15;
    this.bus.connect(hold).connect(this.output); this.listeners = {}; this.loops = {};
    this.engine = new AudioWorkletNode(ctx, 'car-engine', { numberOfInputs: 0, outputChannelCount: [2], processorOptions: { car, engine } });
    this.engine.connect(this.bus);
    this.engine.port.onmessage = ({ data: [what, value] }) => {
      if (what === 'state') this.state = value;
      this.listeners[what]?.forEach(f => f(value));
    };
    if (car === 'suv') this.on('cold', () => this.play('hound'));   // the hound wakes up with a cold engine
    this.buffers = Object.fromEntries(EFFECTS.map(name => {
      const { data } = makeEffect(name, car, ctx.sampleRate), b = ctx.createBuffer(1, data.length, ctx.sampleRate);
      b.copyToChannel(data, 0); return [name, b];
    }));
  }
  on(what, f) { (this.listeners[what] ??= []).push(f); return this; }
  send(what, value) { this.engine.port.postMessage([what, value]); }
  start(cold) { this.send('start', cold); }                  // start(true) = always a cold start
  stop() { this.send('stop'); }
  throttle(x) { this.send('throttle', x); }
  rpm(x) { this.send('rpm', x); }
  gear(g) { this.send('setGear', g); }
  flame(strength = 1) { this.send('flame', strength); }
  heartbeat(on) { this.send('heartbeat', on); }
  play(name) {
    const s = this.ctx.createBufferSource(); s.buffer = this.buffers[name]; s.connect(this.bus); s.start(); return s;
  }
  hold(name, on, rise, fall) {
    const t = this.ctx.currentTime, old = this.loops[name];
    if (on && !old) {
      const s = this.ctx.createBufferSource(), g = this.ctx.createGain(); s.buffer = this.buffers[name]; s.loop = true;
      g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(1, t + rise);
      if (name === 'horn') { s.playbackRate.setValueAtTime(.965, t); s.playbackRate.linearRampToValueAtTime(1, t + .05); }
      s.connect(g).connect(this.bus); s.start(t); this.loops[name] = { s, g, t };
    } else if (!on && old) {
      old.g.gain.cancelScheduledValues(t); old.g.gain.setTargetAtTime(0, t, fall); old.s.stop(t + fall * 8); delete this.loops[name];
    }
  }
  horn(on) { this.hold('horn', on, .018, .022); }
  indicator(on) { this.hold('indicator', on, .001, .004); }
  // True while the indicator lamps should be lit, in step with the ticking
  get lampLit() { const l = this.loops.indicator, T = this.buffers.indicator.duration; return !!l && (this.ctx.currentTime - l.t) % T < T / 2; }
  dispose() { this.send('dispose'); for (const n in this.loops) this.hold(n, false, 0, .01); this.output.disconnect(); }
}
