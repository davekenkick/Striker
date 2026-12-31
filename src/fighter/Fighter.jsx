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
      currentAction.current = actions[`stance_${stance}`];
      playOnce(currentAction.current);
      return;
    }

    const switchAction = actions[`switch_to_${stance}`];
    currentAction.current.fadeOut(blendSeconds);
    playOnce(switchAction);
    switchAction.fadeIn(blendSeconds);
    currentAction.current = switchAction;
  }, [actions, stance]);

  // TEMPORARY: J throws a jab, until there is a Play button
  useEffect(() => {
    function handleKeyDown(event) {
      const isMoving = currentAction.current.isRunning();
      if (event.code !== 'KeyJ' || isMoving) return;

      // No fade needed, because the jab starts in the guard the fighter is already in
      currentAction.current.stop();
      currentAction.current = actions[`jab_${stance}`];
      currentAction.current.timeScale = 0.3; // Slow down the jab so it is easier to see[][][][][]
      playOnce(currentAction.current);
    }

    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, [actions, stance]);

  // <primitive> puts an existing Three.js object into the scene
  return <primitive object={model} position={position} />;
}

// Plays an animation once, then holds its last frame
function playOnce(action) {
  action.setLoop(LoopOnce, 1);
  action.clampWhenFinished = true;
  action.reset().play();
}
