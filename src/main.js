import * as THREE from 'three';
import { createScene } from './scene/scene.js';
import { createCamera, createCameraControls } from './scene/camera.js';
import { createRenderer, handleWindowResize } from './scene/renderer.js';
import { createFighter, updateFighter } from './fighter/fighter.js';

const scene = createScene();
const camera = createCamera();
const renderer = createRenderer();
createCameraControls(camera, renderer);
handleWindowResize(camera, renderer);

// Waits for the model to load before drawing the first frame
const fighter = await createFighter();
scene.add(fighter.model);
fighter.model.position.set(0, 0, -1); // Set fighter pos.

// Measures the time between frames
const timer = new THREE.Timer();

// Updates the fighter, then draws one frame from the camera's view
function renderFrame() {
  timer.update();
  updateFighter(fighter, timer.getDelta());
  renderer.render(scene, camera);
}

// Calls renderFrame repeatedly, usually 60 times a second
renderer.setAnimationLoop(renderFrame);
