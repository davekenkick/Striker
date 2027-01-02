import { useEffect, useMemo, useRef } from 'react';
import { useAnimations, useGLTF } from '@react-three/drei';
import { useFrame } from '@react-three/fiber';
import { LoopOnce } from 'three';
import { moves } from '../moves.js';

// How long one animation takes to fade into the next. This smooths out
// flipping the stance again before the fighter has finished switching.
const blendSeconds = 0.15;

// Loads the fighter model and shows its stance. Changing the stance plays the switch step,
// and turning on isPlaying performs the sequence once.
export function Fighter({ position, stance, sequence, isPlaying, onSequenceEnd }) {
  const { scene: model, animations } = useGLTF('/models/fighter.glb');
  const animationsWithCopies = useMemo(() => addCopies(animations), [animations]);
  // Also moves the animation forward every frame
  const { actions, mixer } = useAnimations(animationsWithCopies, model);
  mixer.timeScale = 0.25; // ADJUST SPEED FOR TESTING!
  const currentAction = useRef(null);
  // The position in the sequence of the move that starts next
  const nextIndex = useRef(0);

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

  // Checks every frame whether the next move in the sequence can start
  useFrame(() => {
    if (!isPlaying) {
      nextIndex.current = 0;
      return;
    }
    // Play can be pressed before the fighter has loaded
    if (!currentAction.current) return;

    const isFinished = !currentAction.current.isRunning();
    const previousMove = sequence[nextIndex.current - 1];
    const nextMove = sequence[nextIndex.current];

    if (!nextMove) {
      if (isFinished) onSequenceEnd();
      return;
    }

    // The first move has no move before it, but it does wait for a stance switch to finish
    const canStart = previousMove
      ? currentAction.current.time >= moves[previousMove.name].nextMoveStart
      : isFinished;

    if (canStart) {
      startMove(nextMove, previousMove);
      nextIndex.current += 1;
    }
  });

  // Blends the rest of the current animation into the move.
  // previousMove is undefined for the first move in the sequence.
  function startMove(move, previousMove) {
    const { animation, side, windUpEnd } = moves[move.name];
    const previousAction = currentAction.current;
    const secondsLeft = previousAction.getClip().duration - previousAction.time;

    // An animation can't blend into itself, so a repeated move plays its copy
    const actionName = `${animation}_${stance}`;
    const isRepeated = previousAction === actions[actionName];
    const nextAction = isRepeated ? actions[`${actionName}_copy`] : actions[actionName];

    playOnce(nextAction);

    // A strike from the other side leaves this side already pulled back
    const isPulledBack = previousMove && moves[previousMove.name].side !== side;
    if (windUpEnd && isPulledBack) nextAction.time = windUpEnd;

    previousAction.crossFadeTo(nextAction, secondsLeft);
    currentAction.current = nextAction;
  }

  // <primitive> puts an existing Three.js object into the scene
  return <primitive object={model} position={position} />;
}

// Adds a second copy of every animation, such as "jab_orthodox_copy"
function addCopies(animations) {
  const copies = animations.map((animation) => {
    const copy = animation.clone();
    copy.name = `${animation.name}_copy`;
    return copy;
  });
  return [...animations, ...copies];
}

// Plays an animation once, then holds its last frame
function playOnce(action) {
  action.setLoop(LoopOnce, 1);
  action.clampWhenFinished = true;
  action.reset().play();
}
