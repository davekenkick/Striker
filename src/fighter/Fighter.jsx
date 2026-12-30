import { useEffect, useRef } from 'react';
import { useAnimations, useGLTF } from '@react-three/drei';
import { LoopOnce } from 'three';

// How long one animation takes to fade into the next. This smooths out
// flipping the stance again before the fighter has finished switching.
const blendSeconds = 0.15;

// Loads the fighter model and shows its stance. Changing the stance plays the switch step.
export function Fighter({ position, stance }) {
  const { scene: model, animations } = useGLTF('/models/fighter.glb');
  // Also moves the animation forward every frame
  const { actions } = useAnimations(animations, model);
  const currentAction = useRef(null);

  useEffect(() => {
    // On load there is nothing to switch from, so the fighter just stands in its stance
    if (!currentAction.current) {
      currentAction.current = actions[`stance_${stance}`].play();
      return;
    }

    const switchAction = actions[`switch_to_${stance}`];
    // Plays once, then holds the last frame, which is the new stance
    switchAction.setLoop(LoopOnce, 1);
    switchAction.clampWhenFinished = true;

    currentAction.current.fadeOut(blendSeconds);
    switchAction.reset().fadeIn(blendSeconds).play();
    currentAction.current = switchAction;
  }, [actions, stance]);

  // <primitive> puts an existing Three.js object into the scene
  return <primitive object={model} position={position} />;
}
