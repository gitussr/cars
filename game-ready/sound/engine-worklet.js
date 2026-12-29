import { EngineSim } from './engine-core.js';

registerProcessor('car-engine', class extends AudioWorkletProcessor {
  constructor(o) {
    super();
    this.sim = new EngineSim(sampleRate, o.processorOptions.car, (Math.random() * 2 ** 31) | 1, o.processorOptions.engine);
    this.block = 0; this.alive = true;
    this.port.onmessage = ({ data: [what, value] }) => {
      const s = this.sim;
      if (what === 'throttle') s.throttle = Math.min(1, Math.max(0, value));
      else if (what === 'rpm') s.remote = value;
      else if (what === 'dispose') this.alive = false;
      else s[what](value ?? undefined);          // start, stop, setGear, flame
    };
  }
  process(_, [out]) {
    this.sim.process(out[0], out[1] ?? new Float32Array(out[0].length));
    for (const e of this.sim.events.splice(0)) this.port.postMessage(e);
    if (++this.block % 8 === 0) this.port.postMessage(['state', { rpm: this.sim.rpm, gear: this.sim.gear, speed: this.sim.speed * 3.6, state: this.sim.state }]);
    return this.alive;
  }
});
