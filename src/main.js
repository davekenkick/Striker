// Loads the whole Three.js library under the name THREE
import * as THREE from 'three';
// Loads the mouse controls (orbit, zoom, pan)
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

// Creates the 3D world that holds every object
const scene = new THREE.Scene();
// OPTIONAL: dark background color (default is black)
scene.background = new THREE.Color('#1a1d24');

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
camera.position.set(8, 6, 8);

// Creates the renderer, which draws the scene (antialias smooths jagged edges)
const renderer = new THREE.WebGLRenderer({ antialias: true });
// OPTIONAL: sharper image on high-resolution screens, capped at 2x
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
// Makes the canvas fill the window
renderer.setSize(window.innerWidth, window.innerHeight);
// Puts the canvas on the page
document.body.appendChild(renderer.domElement);

// Lets the mouse move the camera, and points it at the center
const cameraControls = new OrbitControls(camera, renderer.domElement);
// OPTIONAL: limits how far you can zoom out
cameraControls.maxDistance = 14;
// OPTIONAL: stops the camera from orbiting below the ground
cameraControls.maxPolarAngle = THREE.MathUtils.degToRad(88);

// OPTIONAL: soft light from everywhere, so shadowed sides aren't black
const ambientLight = new THREE.AmbientLight('white', 0.6);
// OPTIONAL: adds that light to the scene
scene.add(ambientLight);

// Creates a light that shines in one direction, like the sun
const sunLight = new THREE.DirectionalLight('white', 2.5);
// Sets where the light shines from
sunLight.position.set(3, 4, 5);
// Adds the sun to the scene
scene.add(sunLight);

// Width and length of the ground
const groundSize = 10;
// The ground's shape: a flat square
const groundGeometry = new THREE.PlaneGeometry(groundSize, groundSize);
// The ground's surface: gray, and it reacts to light
const groundMaterial = new THREE.MeshStandardMaterial({ color: '#4a4f59' });
// Combines the shape and surface into one object
const ground = new THREE.Mesh(groundGeometry, groundMaterial);
// Lays the ground flat (planes start upright)
ground.rotation.x = -Math.PI / 2;
// Adds the ground to the scene
scene.add(ground);

// grid lines, 10 wide with 10 squares per side
const grid = new THREE.GridHelper(groundSize, groundSize, '#9aa3b2', '#666d7a');
//  lifts the grid slightly so it doesn't flicker against the ground
grid.position.y = 0.01;
// adds the grid to the scene
scene.add(grid);

// Runs when the window changes size
function handleResize() {
  // Updates the camera to the new screen shape
  camera.aspect = window.innerWidth / window.innerHeight;
  // Applies that change (the camera ignores it otherwise)
  camera.updateProjectionMatrix();
  // Resizes the canvas to match
  renderer.setSize(window.innerWidth, window.innerHeight);
}

// Draws one frame...
function renderFrame() {
  // Draws the scene from the camera's view
  renderer.render(scene, camera);
}

//calls handleResize on window resize
window.addEventListener('resize', handleResize);
// Calls renderFrame repeatedly, usually 60 times a second
renderer.setAnimationLoop(renderFrame);