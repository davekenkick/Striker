import { Suspense } from 'react';
import { Canvas } from '@react-three/fiber';
import { OrbitControls } from '@react-three/drei';
import { MathUtils } from 'three';
import { Environment } from './Environment.jsx';
import { Fighter } from '../fighter/Fighter.jsx';

// The camera that looks at the scene
const cameraSettings = {
  // How wide the camera sees, in degrees
  fov: 60,
  // Anything closer than near or farther than far isn't drawn
  near: 0.1,
  far: 100,
  // Starts 3 meters to the fighter's right, for a side view (the fighter faces +Z)
  position: [-3, 1.4, 0],
};

// The 3D view, filling the whole window
export function FightScene({ stance }) {
  return (
    <div className="fixed inset-0">
      {/* flat turns off React Three Fiber's automatic color adjustment */}
      <Canvas flat camera={cameraSettings}>
        <Environment />

        {/* Shows the rest of the scene while the fighter downloads */}
        <Suspense>
          <Fighter position={[0, 0, -1]} stance={stance} />
        </Suspense>

        {/* Lets the mouse orbit, zoom and pan */}
        <OrbitControls
          // Looks at the fighter's chest, 1 meter up, instead of at the floor
          target={[0, 1, 0]}
          // OPTIONAL: limits how far you can zoom out
          maxDistance={14}
          // OPTIONAL: stops the camera from orbiting below the ground
          maxPolarAngle={MathUtils.degToRad(88)}
          // OPTIONAL: stops the camera from gliding after you let go
          enableDamping={false}
        />
      </Canvas>
    </div>
  );
}
