import { createScene } from './scene/scene.js';
import { createCamera, createCameraControls } from './scene/camera.js';
import { createRenderer, handleWindowResize } from './scene/renderer.js';

const scene = createScene();
const camera = createCamera();
const renderer = createRenderer();
createCameraControls(camera, renderer);
handleWindowResize(camera, renderer);

// Draws one frame from the camera's view
function renderFrame() {
  renderer.render(scene, camera);
}

// Calls renderFrame repeatedly, usually 60 times a second
renderer.setAnimationLoop(renderFrame);
