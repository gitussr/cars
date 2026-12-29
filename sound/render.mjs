// Writes every sound as a WAV file into sound/wav:  node sound/render.mjs
import { mkdirSync, writeFileSync } from 'node:fs';
import { EngineSim } from './engine-core.js';
import { makeEffect, EFFECTS } from './effects.js';

const SR = 48000, dir = new URL('./wav/', import.meta.url);

export const SCENES = {      // [seconds, action]
  cold_start: [7, [[.2, s => s.start(true)]]],
  warm_start_stop: [5.5, [[.2, s => { s.warm = 1; s.start(false); }], [3.6, s => s.stop()]]],
  idle: [6, [], 'warm'],
  rev: [8, [[.6, s => s.throttle = .7], [.95, s => s.throttle = 0], [2.3, s => s.throttle = 1], [3.0, s => s.throttle = 0], [4.8, s => s.throttle = 1], [6.1, s => s.throttle = 0]], 'warm'],
  race: [21, [[.5, s => { s.setGear(1); s.throttle = 1; }], [13, s => s.throttle = 0], [14.6, s => s.throttle = 1], [17.4, s => s.throttle = 0]], 'warm'],
  flame: [3, [[.5, s => s.flame(1)]], 'warm'],
};
// The heavy car needs more time to reach full speed
const HEAVY_RACE = [38, [[.5, s => { s.setGear(1); s.throttle = 1; }], [32, s => s.throttle = 0]], 'warm'];
export function renderScene(name, car, sr = SR, log, engine) {
  const [seconds, actions, warm] = name === 'race' && car === 'suv' ? HEAVY_RACE : SCENES[name], sim = new EngineSim(sr, car, 12345, engine), n = Math.round(seconds * sr);
  const L = new Float32Array(n), R = new Float32Array(n), todo = [...actions];
  if (warm) { sim.warm = 1; sim.start(false); const x = new Float32Array(sr * 3); sim.process(x, new Float32Array(sr * 3)); sim.events.length = 0; }
  for (let i = 0; i < n; i += 128) {
    while (todo.length && i / sr >= todo[0][0]) todo.shift()[1](sim);
    sim.process(L.subarray(i, i + 128), R.subarray(i, i + 128)); log?.push([i / sr, sim.rpm, sim.gear, sim.speed * 3.6, ...sim.events.splice(0).map(e => e[0])]);
  }
  if (name === 'cold_start' && car === 'suv') makeEffect('hound', car, sr).data.forEach((v, i) => { const k = i + Math.round(.2 * sr); L[k] = Math.tanh(L[k] + .8 * v); R[k] = Math.tanh(R[k] + .8 * v); });
  return [L, R];
}
export function wav(channels, sr = SR) {
  const n = channels[0].length, c = channels.length, b = Buffer.alloc(44 + n * c * 2);
  b.write('RIFF', 0); b.writeUInt32LE(36 + n * c * 2, 4); b.write('WAVEfmt ', 8); b.writeUInt32LE(16, 16); b.writeUInt16LE(1, 20); b.writeUInt16LE(c, 22);
  b.writeUInt32LE(sr, 24); b.writeUInt32LE(sr * c * 2, 28); b.writeUInt16LE(c * 2, 32); b.writeUInt16LE(16, 34); b.write('data', 36); b.writeUInt32LE(n * c * 2, 40);
  for (let i = 0; i < n; i++) for (let k = 0; k < c; k++) b.writeInt16LE(Math.round(Math.max(-1, Math.min(1, channels[k][i])) * 32767), 44 + (i * c + k) * 2);
  return b;
}
if (process.argv[1]?.endsWith('render.mjs')) {
  mkdirSync(dir, { recursive: true });
  for (const car of ['suv', 'race23']) {
    for (const name in SCENES) { const t = performance.now(), x = renderScene(name, car); console.log(car, name, `${((performance.now() - t) / (x[0].length / SR) / 10).toFixed(1)}% of real time`); writeFileSync(new URL(`${car}_${name}.wav`, dir), wav(x)); }
    for (const name of EFFECTS) {
      if (name === 'hound' && car !== 'suv') continue;
      let { data, loop } = makeEffect(name, car, SR);
      if (loop) { const once = data, k = Math.ceil(1.4 * SR / once.length); data = new Float32Array(once.length * k); for (let i = 0; i < k; i++) data.set(once, i * once.length); if (name === 'horn') for (let i = 0; i < 1500; i++) { data[i] *= i / 1500; data[data.length - 1 - i] *= i / 1500; } }
      writeFileSync(new URL(`${car}_${name}.wav`, dir), wav([data]));
    }
  }
}
