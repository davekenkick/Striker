// Loads the whole Three.js library under the name THREE
import * as THREE from 'three';
// Loads the mouse controls (orbit, zoom, pan)
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

// Creates the camera that looks at the scene
export function createCamera() {
  // How wide the camera sees, in degrees
  const fieldOfView = 60;
  // Screen shape, so objects don't look stretched
  const aspectRatio = window.innerWidth / window.innerHeight;
  // Anything closer than this isn't drawn
  const nearestVisibleDistance = 0.1;
  // Anything farther than this isn't drawn
  const farthestVisibleDistance = 100;
  // Creates the camera using the four values above
  const camera = new THREE.PerspectiveCamera(
    fieldOfView,
    aspectRatio,
    nearestVisibleDistance,
    farthestVisibleDistance,
  );
  // Starts 3 meters to the fighter's right, for a side view (the fighter faces +Z)
  camera.position.set(-3, 1.4, 0);

  return camera;
}

// Lets the mouse move the camera, and points it at the fighter
export function createCameraControls(camera, renderer) {
  const cameraControls = new OrbitControls(camera, renderer.domElement);
  // Looks at the fighter's chest, 1 meter up, instead of at the floor
  cameraControls.target.set(0, 1, 0);
  // Applies the new target (the controls ignore it otherwise)
  cameraControls.update();
  // OPTIONAL: limits how far you can zoom out
  cameraControls.maxDistance = 14;
  // OPTIONAL: stops the camera from orbiting below the ground
  cameraControls.maxPolarAngle = THREE.MathUtils.degToRad(88);

  return cameraControls;
}
