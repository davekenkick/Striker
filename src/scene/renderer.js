// Loads the whole Three.js library under the name THREE
import * as THREE from 'three';

// Creates the renderer, which draws the scene, and puts its canvas on the page
export function createRenderer() {
  // antialias smooths jagged edges
  const renderer = new THREE.WebGLRenderer({ antialias: true });
  // OPTIONAL: sharper image on high-resolution screens, capped at 2x
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  // Makes the canvas fill the window
  renderer.setSize(window.innerWidth, window.innerHeight);
  // Puts the canvas on the page
  document.body.appendChild(renderer.domElement);

  return renderer;
}

// Keeps the camera and canvas matched to the window when its size changes
export function handleWindowResize(camera, renderer) {
  // Runs when the window changes size
  function handleResize() {
    // Updates the camera to the new screen shape
    camera.aspect = window.innerWidth / window.innerHeight;
    // Applies that change (the camera ignores it otherwise)
    camera.updateProjectionMatrix();
    // Resizes the canvas to match
    renderer.setSize(window.innerWidth, window.innerHeight);
  }

  // Calls handleResize on window resize
  window.addEventListener('resize', handleResize);
}
