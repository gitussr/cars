import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';

// turbobreak-suv-garage.glb = Game Garage, turbobreak-suv-drive.glb = driving
const { scene: car } = await new GLTFLoader().loadAsync('turbobreak-suv-drive.glb');
scene.add(car);              // your game's scene. Metres, wheels on y = 0, nose points to +Z
// car.rotation.y = Math.PI; // use this if your game drives towards -Z

const steer = ['Steer_FL', 'Steer_FR'].map(n => car.getObjectByName(n));
const wheels = ['Wheel_FL', 'Wheel_FR', 'Wheel_RL', 'Wheel_RR'].map(n => car.getObjectByName(n));

// call every frame: angle in radians (+ = left), speed in metres per second
export function updateCar(angle, speed, dt) {
  steer.forEach(s => { s.rotation.y = angle; });
  wheels.forEach(w => { w.rotation.x += (speed / 0.419) * dt; });
}
// The black paint needs something to reflect: set scene.environment (an HDRI or RoomEnvironment).
