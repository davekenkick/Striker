// Every move a fighter can perform.
// animation is its name in fighter.glb, without the stance.
// nextMoveStart is how many seconds into the move the next one can start.
// A lower number makes combos faster. Keep it above the moment the strike lands.
export const moves = {
  Jab: { animation: 'jab', nextMoveStart: 0.34 },
  Cross: { animation: 'cross', nextMoveStart: 0.42 },
};
