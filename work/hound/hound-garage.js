// Garage option: the player picks the bonnet hound: 'silver', 'gold' or 'none'.
// Works with turbobreak-suv-garage-hound.glb and turbobreak-suv-drive-hound.glb.
// Only the metal changes, so one car file serves all choices and switching is instant.
//
//   import { setHound } from './hound-garage.js';
//   setHound(car, 'gold');                       // car = the loaded gltf.scene
//   localStorage.setItem('hound', 'gold');       // remember the choice
//   setHound(car, localStorage.getItem('hound') ?? 'silver');   // after loading any car

// Red eyes, dark until the car starts:
//   const eyes = houndEyes(car);
//   eyes.start();        // when the engine starts: two flickers, then a steady glow
//   eyes.stop();         // when the engine stops: fades out
//   eyes.update(dt);     // every frame, dt in seconds

// Linear colour and roughness, the same values as hound-silver.glb and hound-gold.glb.
export const HOUND_FINISHES = {
  silver: { color: [0.85, 0.889, 0.945], roughness: 0.188 },
  gold: { color: [0.96, 0.525, 0.155], roughness: 0.192 },
};

export function setHound(car, choice) {
  const finish = HOUND_FINISHES[choice];
  if (!finish && choice !== 'none') throw new Error(`Unknown hound finish: ${choice}`);
  const hound = car.getObjectByName('Emblem_Hound');
  if (!hound) throw new Error('This car file has no Emblem_Hound');
  hound.visible = choice !== 'none';
  if (!finish) return;
  hound.traverse(part => {
    // The thin black joint line under the base keeps its own material.
    if (!part.isMesh || !/^Hound_(Silver|Gold)$/.test(part.material.name)) return;
    if (!part.userData.ownHoundMetal) {
      part.material = part.material.clone();    // so other cars in the scene keep theirs
      part.userData.ownHoundMetal = true;
    }
    part.material.color.setRGB(...finish.color);
    part.material.roughness = finish.roughness;
    part.material.name = choice === 'gold' ? 'Hound_Gold' : 'Hound_Silver';
  });
}

export function houndEyes(car, brightness = 6) {
  const eyes = car.getObjectByName('Emblem_Hound_Eyes');
  if (!eyes) throw new Error('This car file has no Emblem_Hound_Eyes');
  const lamps = [];
  eyes.traverse(part => {
    if (!part.isMesh || part.material.name !== 'Hound_Eyes') return;
    part.material = part.material.clone();
    part.material.emissive.setRGB(1, 0.012, 0.004);
    lamps.push(part.material);
  });
  // Brightness over the first second after the start: flicker, flicker, glow.
  const steps = [[0, 0], [0.08, 0.7], [0.18, 0.05], [0.32, 0.9], [0.42, 0.2], [1.0, 1]];
  let on = false, time = 0, level = 0;
  const show = () => lamps.forEach(m => { m.emissiveIntensity = level * brightness; });
  show();
  return {
    start() { if (!on) { on = true; time = 0; } },
    stop() { on = false; },
    update(dt) {
      if (on) {
        time += dt;
        const i = steps.findIndex(([t]) => t > time);
        if (i < 0) level = 1;
        else {
          const [t0, a] = steps[i - 1], [t1, b] = steps[i];
          level = a + (b - a) * (time - t0) / (t1 - t0);
        }
      } else level = Math.max(0, level - dt / 0.6);
      show();
    },
    get level() { return level; },
  };
}
