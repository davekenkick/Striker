// Loads the whole Three.js library under the name THREE
import * as THREE from 'three';
// Loads the reader for .glb model files
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';

// Loads the fighter model and starts it in its fighting stance
export async function createFighter() {
  const loader = new GLTFLoader();
  // Waits for the file to download (it lives in the public folder)
  const fighterFile = await loader.loadAsync('/models/fighter.glb');
  const model = fighterFile.scene;

  // Plays animations on the model
  const animationMixer = new THREE.AnimationMixer(model);
  const stance = THREE.AnimationClip.findByName(fighterFile.animations, 'stance');
  animationMixer.clipAction(stance).play();

  return { model, animationMixer };
}

// Moves the fighter's animation forward by the time since the last frame
export function updateFighter(fighter, secondsSinceLastFrame) {
  fighter.animationMixer.update(secondsSinceLastFrame);
}
