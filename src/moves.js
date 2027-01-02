// The kinds of moves, in the order the Moves panel shows them
export const categories = ['Punches', 'Kicks', 'Knees', 'Elbows', 'Evasion', 'Blocks', 'Parries'];

// Every move a fighter can perform.
// category is one of the names above, and must be spelled the same.
// animation is its name in fighter.glb, without the stance.
// side is the hand that strikes: 'lead' or 'rear'.
// windUpEnd is how many seconds into the move its wind-up ends. The wind-up is skipped after a
// strike from the other side, which has already turned the body back. Leave it out if there isn't one.
// nextMoveStart is how many seconds into the move the next one can start.
// A lower number makes combos faster. Keep it above the moment the strike lands.
export const moves = {
  Jab: { category: 'Punches', animation: 'jab', side: 'lead', nextMoveStart: 0.34 },
  Cross: { category: 'Punches', animation: 'cross', side: 'rear', nextMoveStart: 0.42 },
  'Lead Hook': {
    category: 'Punches',
    animation: 'lead_hook',
    side: 'lead',
    windUpEnd: 0.125,
    nextMoveStart: 0.46,
  },
};
