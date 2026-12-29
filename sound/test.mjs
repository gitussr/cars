// node sound/test.mjs : checks the calculated sounds
import assert from 'node:assert/strict';
import { EngineSim, CARS, ENGINES } from './engine-core.js';
import { makeEffect, EFFECTS } from './effects.js';
const sr = 48000;
const level = (x, f) => { let a = 0, b = 0; for (let i = 0; i < x.length; i++) { const w = .5 - .5 * Math.cos(2 * Math.PI * i / x.length), p = 2 * Math.PI * f * i / sr; a += w * x[i] * Math.cos(p); b += w * x[i] * Math.sin(p); } return Math.hypot(a, b) / x.length; };
const run = (s, sec) => { const L = new Float32Array(Math.round(sec * sr)), R = new Float32Array(L.length); s.process(L, R); return [L, R]; };
const fine = (x, what) => { let top = 0; for (const v of x) { assert(Number.isFinite(v), what); top = Math.max(top, Math.abs(v)); } assert(top <= 1, what + ' clips'); return top; };
for (const car in CARS) for (const engine in ENGINES) {
  const what = `${car} ${engine}`, s = new EngineSim(sr, car, 7, engine);
  assert.equal(fine(run(s, .2)[0], what), 0, 'silent when off');
  s.start(true); fine(run(s, 4)[0], what); assert.equal(s.state, 'running'); assert(s.rpm > CARS[car].idle * .9 && s.rpm < CARS[car].flare, what + ' idle ' + s.rpm);
  // The note must match the engine speed: cylinders x rpm / 120
  s.remote = 4000; s.throttle = .8; run(s, .6); const x = run(s, 1); const mono = x[0].map((v, i) => v + x[1][i]);
  const f = ENGINES[engine].fire.length * 4000 / 120; // (a pipe can swallow one of the notes, so look at the first three multiples)
  const on = Math.max(...[1, 2, 3].map(k => level(mono, f * k))), off = Math.max(...[1, 2, 3].map(k => level(mono, f * k * 1.027)));
  assert(on > 6 * off, `${what} note at ${f} Hz: ${(on / off).toFixed(1)}`);
  s.remote = null; s.throttle = 1; fine(run(s, 2.5)[0], what); assert(s.rpm < CARS[car].redline * 1.06, what + ' limiter ' + s.rpm);
  s.throttle = 0; s.flame(); fine(run(s, 1)[0], what);
  s.setGear(1); s.throttle = 1; run(s, 12); assert(s.gear >= 4, what + ' changes gear: ' + s.gear);
  s.stop(); run(s, 3.5); assert.equal(s.state, 'off', what + ' stops'); assert(fine(run(s, .5)[1], what) < .001, 'silent after stop');
}
for (const car in CARS) for (const name of EFFECTS) {
  const { data, loop } = makeEffect(name, car, sr); assert(fine(data, name) > .1);
  // A loop may not jump more at the seam than it does anywhere else; a single sound must fade to nothing
  let step = 0; for (let i = 1; i < data.length; i++) step = Math.max(step, Math.abs(data[i] - data[i - 1]));
  assert(loop ? Math.abs(data[0] - data.at(-1)) <= step : Math.abs(data.at(-1)) < .001, `${car} ${name} ends cleanly`);
}
console.log('all sound checks passed');
