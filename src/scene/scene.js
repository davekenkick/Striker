// Loads the whole Three.js library under the name THREE
import * as THREE from 'three';

// Builds the 3D world: background, lights, ground and grid
export function createScene() {
  // Creates the 3D world that holds every object
  const scene = new THREE.Scene();
  // OPTIONAL: dark background color (default is black)
  scene.background = new THREE.Color('#1a1d24');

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

  return scene;
}
