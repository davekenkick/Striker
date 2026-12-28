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
  // Moves the camera right, up and back (it starts at the center)
  camera.position.set(-0.21, 3.46, 8.71);

  return camera;
}

// Lets the mouse move the camera, and points it at the center
export function createCameraControls(camera, renderer) {
  const cameraControls = new OrbitControls(camera, renderer.domElement);
  // OPTIONAL: limits how far you can zoom out
  cameraControls.maxDistance = 14;
  // OPTIONAL: stops the camera from orbiting below the ground
  cameraControls.maxPolarAngle = THREE.MathUtils.degToRad(88);

  return cameraControls;
}
