import { flushSync } from 'react-dom';

const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

// The move buttons you can see in the sequence. This leaves out the move being
// dragged, which is hidden, and the preview, which is a <div>.
export function findVisibleButtons(sequenceElement) {
  return [...sequenceElement.querySelectorAll('button:not([hidden])')];
}

// Remembers where each move was, makes the change,
// then slides each move from its old spot to its new one.
export function slideMoves(sequenceElement, makeChange) {
  const oldBoxes = new Map();
  for (const button of findVisibleButtons(sequenceElement)) {
    oldBoxes.set(button, button.getBoundingClientRect());
  }

  // React normally updates the page a little later. flushSync makes it update
  // right away, so the new spots can be measured on the next lines.
  flushSync(makeChange);
  if (reduceMotion) return;

  for (const button of findVisibleButtons(sequenceElement)) {
    const oldBox = oldBoxes.get(button);
    const isNewInSequence = !oldBox;
    if (isNewInSequence) continue;

    // Stops a slide that is still running, or it would throw off the measurement
    button.getAnimations().forEach((animation) => animation.cancel());
    const newBox = button.getBoundingClientRect();
    const slideX = oldBox.left - newBox.left;
    const slideY = oldBox.top - newBox.top;
    if (slideX === 0 && slideY === 0) continue;

    button.animate(
      [{ transform: `translate(${slideX}px, ${slideY}px)` }, { transform: 'none' }],
      { duration: 200, easing: 'cubic-bezier(0.2, 0.8, 0.2, 1)' }
    );
  }
}

// The small bounce when a move lands in the sequence
export function settleMove(sequenceElement, index) {
  if (reduceMotion) return;

  const button = findVisibleButtons(sequenceElement)[index];
  button.animate(
    [{ transform: 'scale(1.08)' }, { transform: 'none' }],
    { duration: 180, easing: 'ease-out' }
  );
}
