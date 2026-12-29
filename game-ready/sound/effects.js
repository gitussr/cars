// The short sounds: hound, horn, indicator, doors, locks, gear lever. Calculated, no recordings.
// makeEffect(name, car, sampleRate) gives { data: Float32Array, loop: false | true }

const TP = 2 * Math.PI;
const dice = seed => () => { seed ^= seed << 13; seed ^= seed >>> 17; seed ^= seed << 5; return (seed >>> 0) / 4294967296; };

// Struck metal or panel: a few ringing tones [Hz, level, seconds]
function ring(out, sr, at, tones, level = 1, attack = .0006) {
  const from = Math.round(at * sr);
  for (const [f, a, t] of tones) {
    const end = Math.min(out.length, from + Math.round(t * 7 * sr));
    for (let i = from; i < end; i++) { const s = (i - from) / sr; out[i] += level * a * Math.sin(TP * f * s) * Math.exp(-s / t) * Math.min(1, s / attack); }
  }
}
// A puff of filtered noise: low and high limits in Hz, rise and fall in seconds
function puff(out, sr, at, lo, hi, rise, fall, level, rnd) {
  const from = Math.round(at * sr), kh = 1 - Math.exp(-TP * hi / sr), kl = 1 - Math.exp(-TP * lo / sr);
  let a = 0, b = 0, c = 0;
  for (let i = from; i < Math.min(out.length, from + (rise + fall * 7) * sr); i++) {
    const s = (i - from) / sr; a += kh * (rnd() * 2 - 1 - a); b += kh * (a - b); c += kl * (b - c);
    out[i] += level * (b - c) * (s < rise ? s / rise : Math.exp(-(s - rise) / fall));
  }
}
const latch = (out, sr, at, level, rnd) => {
  ring(out, sr, at, [[1870, .5, .007], [2930, .4, .005], [4310, .25, .003], [640, .5, .012]], level);
  puff(out, sr, at, 900, 7000, .0004, .004, level * 1.4, rnd);
};

const recipes = {
  // The Black Hound: an angry growl that swells while the starter turns, is strongest when the engine
  // catches (1.5 s) and dies away under it. No barks. Shaped by the throat of a very big dog.
  hound(sr, suv, rnd) {
    const n = Math.round(3.3 * sr), o = new Float32Array(n);
    const line = (t, pts) => { for (let i = 1; i < pts.length; i++) if (t < pts[i][0]) { const [a, x] = pts[i - 1], [b, y] = pts[i], q = (t - a) / (b - a); return x + (y - x) * q * q * (3 - 2 * q); } return pts.at(-1)[1]; };
    const pitch = [[0, 58], [.5, 66], [1.1, 82], [1.5, 98], [2.3, 84], [2.8, 66], [3.3, 52]], loud = [[0, 0], [.12, .4], [.6, .5], [1.1, .8], [1.5, 1], [2.1, .8], [2.8, .4], [3.25, 0], [3.3, 0]], open = [[0, .1], [.7, .22], [1.2, .5], [1.5, .75], [2.4, .45], [3.3, .08]];
    const res = [0, 1, 2, 3].map(() => [0, 0]); let ph = 0, jit = 1, slow = 0, shim = 1, count = 0, lp = 0, ns = 0, flut = 0;
    for (let i = 0; i < n; i++) {
      const t = i / sr, f0 = line(t, pitch);
      ph += f0 * jit / sr;
      if (ph >= 1) { ph -= 1; count++; slow += .22 * (rnd() - .5 - slow); jit = 1 + .3 * (rnd() - .5) + .9 * slow; shim = (count % 2 ? 1 : .58) * (1 - .4 * rnd()); }
      const pulse = ph < .55 ? Math.sin(Math.PI * ph / .55) ** 2 * (1 - 1.9 * (ph / .55)) : 0;       // vocal folds snapping shut
      ns += .32 * (rnd() * 2 - 1 - ns);
      flut += (1 + .5 * Math.sin(TP * 27 * t + 3 * Math.sin(TP * 3.1 * t)) - flut) * .02;               // the rattle in a growl
      const src = shim * pulse * 1.6 + ns * (.1 + .5 * (ph < .5 ? 1 : 0)) * .8;
      const amp = line(t, loud) * flut, m = line(t, open);
      let y = 0;
      [[250 + 420 * m, 95, 1.25], [780 + 520 * m, 150, .8], [1650 + 420 * m, 240, .42], [2650 + 300 * m, 360, .2]].forEach(([f, bw, g], q) => {
        const R = Math.exp(-Math.PI * bw / sr), z = res[q], v = src * amp * (1 - R) * 5 + 2 * R * Math.cos(TP * f / sr) * z[0] - R * R * z[1];
        z[1] = z[0]; z[0] = v; y += (q & 1 ? -g : g) * v;
      });
      lp += .012 * (src * amp - lp);                                                                     // chest
      o[i] = Math.tanh(1.5 * (y * .5 + 5 * lp));
    }
    for (const [d, g] of [[.043, .2], [.079, .15], [.131, .1]]) { const D = Math.round(d * sr); let q = 0; for (let i = n - 1; i >= D; i--) o[i] += g * o[i - D]; }
    return o;
  },
  door_open(sr, suv, rnd) {
    const o = new Float32Array(.85 * sr);
    latch(o, sr, .01, .35, rnd); latch(o, sr, .085, .6, rnd);                     // handle, then the lock lets go
    ring(o, sr, .088, suv ? [[92, .5, .05], [181, .3, .03]] : [[165, .4, .05], [322, .35, .045], [540, .2, .04]], .7, .003);
    puff(o, sr, .1, 90, suv ? 650 : 1300, .05, .1, suv ? 1.1 : .7, rnd);          // rubber seal and air
    if (!suv) for (let k = 0; k < 5; k++) ring(o, sr, .2 + k * .06 + .02 * rnd(), [[260 + 40 * k, .09, .02]], .5);
    return o;
  },
  door_shut(sr, suv, rnd) {
    const o = new Float32Array(.95 * sr);
    puff(o, sr, 0, 60, 500, .07, .02, .7, rnd);                                    // air pushed out of the cabin
    if (suv) {                                                                     // heavy, short and deep
      ring(o, sr, .08, [[64, .8, .075], [96, 1, .06], [148, .7, .042], [236, .4, .026], [390, .16, .014]], 1, .003);
      puff(o, sr, .08, 80, 900, .002, .024, 2.6, rnd); latch(o, sr, .086, .3, rnd); latch(o, sr, .112, .16, rnd);
    } else {                                                                       // thin racing door, some rattle
      ring(o, sr, .08, [[88, 1, .055], [141, .7, .042], [233, .4, .03], [377, .18, .02]], 1, .0022);
      puff(o, sr, .08, 90, 1200, .0015, .024, 2.1, rnd); latch(o, sr, .085, .4, rnd);
      for (let k = 0; k < 6; k++) ring(o, sr, .13 + .035 * k + .015 * rnd(), [[420 + 160 * rnd(), .07, .012]], 1 - k * .15);
    }
    return o;
  },
  indicator(sr, suv, rnd) {                                                        // one full blink, loops
    const T = suv ? .70 : .66, o = new Float32Array(Math.round(T * sr)), k = suv ? .85 : 1.12;
    ring(o, sr, .004, [[1480 * k, .5, .008], [2620 * k, .42, .006], [4900 * k, .16, .003], [430 * k, .3, .012]], .8);
    puff(o, sr, .004, 1500, 9000, .0003, .002, .6, rnd);
    ring(o, sr, .004 + T / 2, [[1130 * k, .5, .009], [2080 * k, .36, .006], [3900 * k, .12, .003], [360 * k, .32, .014]], .66);
    puff(o, sr, .004 + T / 2, 1200, 7000, .0003, .002, .45, rnd);
    return o;
  },
  horn(sr, suv) {                                                                  // two horns, one second that loops
    const o = new Float32Array(sr), notes = suv ? [[349, 1], [440, .9]] : [[415, 1], [523, .85]];
    for (const [f, level] of notes) for (let h = 1; h * f < Math.min(9000, sr * .45); h++) {
      const x = h * f, a = level * (.35 / h + .9 * Math.exp(-(((x - (suv ? 1900 : 2500)) / 1150) ** 2)) + .35 * Math.exp(-(((x - 3900) / 900) ** 2)));
      const ph = h * h * .37 + f; for (let i = 0; i < sr; i++) o[i] += a * Math.sin(TP * x * i / sr + ph);
    }
    let sum = 0; for (const v of o) sum += v * v; const g = .5 / Math.sqrt(sum / sr);
    for (let i = 0; i < sr; i++) o[i] = Math.tanh(1.3 * g * o[i]);
    return o;
  },
  lock(sr, suv, rnd) {
    const o = new Float32Array(.42 * sr);
    for (const [at, l] of [[.01, 1], [.05, .6]]) { ring(o, sr, at, [[148, .7, .022], [390, .5, .014], [1240, .25, .007]], l); puff(o, sr, at, 300, 3500, .0006, .009, l * .9, rnd); }
    return o;
  },
  gear_lever(sr, suv, rnd) {
    const o = new Float32Array(.35 * sr);
    ring(o, sr, .01, [[710, .4, .012], [1730, .3, .008]], .6); ring(o, sr, .075, [[132, .7, .028], [420, .5, .02], [980, .35, .014], [2350, .2, .008]], 1);
    puff(o, sr, .02, 700, 4000, .03, .012, .35, rnd); puff(o, sr, .075, 300, 5000, .0005, .008, 1, rnd);
    return o;
  },
};
export const EFFECTS = Object.keys(recipes);
const LEVEL = { hound: .85, door_open: .5, door_shut: .85, indicator: .3, horn: .8, lock: .45, gear_lever: .5 };

export function makeEffect(name, car, sr) {
  const suv = car === 'suv', data = recipes[name](sr, suv, dice(97 + name.length * 31));
  let top = 0; for (const v of data) top = Math.max(top, Math.abs(v));
  const g = LEVEL[name] / top; for (let i = 0; i < data.length; i++) data[i] *= g;
  const loop = name === 'horn' || name === 'indicator';
  if (!loop) { const n = Math.round(.02 * sr); for (let i = 0; i < n; i++) data[data.length - 1 - i] *= i / n; }
  return { data, loop };
}
