import { useEffect } from 'react';
import { useAnimations, useGLTF } from '@react-three/drei';

// Loads the fighter model and holds it in its fighting stance
export function Fighter({ position }) {
  const { scene: model, animations } = useGLTF('/models/fighter.glb');
  // Also moves the animation forward every frame
  const { actions } = useAnimations(animations, model);

  useEffect(() => {
    actions.stance.play();
  }, [actions]);

  // <primitive> puts an existing Three.js object into the scene
  return <primitive object={model} position={position} />;
}
