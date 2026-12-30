// Builds the athletic font (src/fonts/athletic.otf), the slanted sports font
// used for the logo and the stance text.
//
// Run it from the project folder after changing a letter:
//   node fonts/build_athletic_font.js
//
// Letters are drawn upright on a grid and slanted at the end. [0, 0] is the bottom left
// and letters are 10 squares tall. Stems are 3 squares wide and bars are 2 squares thick.
// Outlines go counterclockwise. Holes are the see-through parts, such as inside an O.

import { mkdirSync, writeFileSync } from 'node:fs';
import opentype from 'opentype.js';

const outputFile = new URL('../src/fonts/athletic.otf', import.meta.url);

// Font files measure in units, with 1000 units to the font size
const unitsPerSquare = 70;
// How far a letter leans right for each square of height
const slant = 0.5;

// How far the next letter starts after this one, in squares. Letters with a square
// top right corner need more room, or they would touch the spike of the next letter.
const gapAfterCutCorner = 1.75;
const gapAfterSquareCorner = 2.85;
const spaceWidth = 6;

// Equal space above and below the capitals, so text sits centered in buttons
const spaceAboveBaseline = 850;
const spaceBelowBaseline = 150;

const upperHole = [[3, 6], [6, 6], [6, 8], [3, 8]];
const lowerHole = [[3, 2], [6, 2], [6, 4], [3, 4]];
const tallHole = [[3, 2], [6, 2], [6, 8], [3, 8]];

const letters = {
  A: {
    width: 9,
    outline: [[0, 0], [3, 0], [3, 3], [6, 3], [6, 0], [9, 0], [9, 8], [7, 10], [-2, 10], [0, 8]],
    holes: [[[3, 5], [6, 5], [6, 8], [3, 8]]],
  },
  B: {
    width: 9,
    outline: [[0, 0], [7, 0], [9, 2], [9, 4], [8, 5], [9, 6], [9, 8], [7, 10], [-2, 10], [0, 8]],
    holes: [upperHole, lowerHole],
  },
  C: {
    width: 9,
    hasSquareCorner: true,
    outline: [[2, 0], [9, 0], [9, 2], [3, 2], [3, 8], [9, 8], [9, 10], [-2, 10], [0, 8], [0, 2]],
  },
  D: {
    width: 9,
    outline: [[0, 0], [7, 0], [9, 2], [9, 8], [7, 10], [-2, 10], [0, 8]],
    holes: [tallHole],
  },
  E: {
    width: 9,
    hasSquareCorner: true,
    outline: [[0, 0], [9, 0], [9, 2], [3, 2], [3, 4], [8, 4], [8, 6], [3, 6], [3, 8], [9, 8], [9, 10], [-2, 10], [0, 8]],
  },
  F: {
    width: 9,
    hasSquareCorner: true,
    outline: [[0, 0], [3, 0], [3, 4], [8, 4], [8, 6], [3, 6], [3, 8], [9, 8], [9, 10], [-2, 10], [0, 8]],
  },
  G: {
    width: 9,
    hasSquareCorner: true,
    outline: [[2, 0], [9, 0], [9, 6], [5, 6], [5, 4], [6, 4], [6, 2], [3, 2], [3, 8], [9, 8], [9, 10], [-2, 10], [0, 8], [0, 2]],
  },
  H: {
    width: 9,
    hasSquareCorner: true,
    outline: [[0, 0], [3, 0], [3, 4], [6, 4], [6, 0], [9, 0], [9, 10], [6, 10], [6, 6], [3, 6], [3, 10], [-2, 10], [0, 8]],
  },
  I: {
    width: 3,
    hasSquareCorner: true,
    outline: [[0, 0], [3, 0], [3, 10], [-2, 10], [0, 8]],
  },
  J: {
    width: 9,
    hasSquareCorner: true,
    outline: [[2, 0], [9, 0], [9, 10], [4, 10], [6, 8], [6, 2], [3, 2], [3, 4], [0, 4], [0, 2]],
  },
  K: {
    width: 9.5,
    hasSquareCorner: true,
    outline: [[0, 0], [3, 0], [3, 4], [4.25, 4], [7, 0], [10, 0], [6.9, 5], [9.5, 10], [6.2, 10], [4.2, 6], [3, 6], [3, 10], [-2, 10], [0, 8]],
  },
  L: {
    width: 8,
    outline: [[0, 0], [8, 0], [8, 2], [3, 2], [3, 10], [-2, 10], [0, 8]],
  },
  M: {
    width: 12,
    hasSquareCorner: true,
    outline: [[0, 0], [3, 0], [3, 6], [6, 2.5], [9, 6], [9, 0], [12, 0], [12, 10], [9, 10], [6, 6], [3, 10], [-2, 10], [0, 8]],
  },
  N: {
    width: 9,
    hasSquareCorner: true,
    outline: [[0, 0], [3, 0], [3, 6], [6, 0], [9, 0], [9, 10], [6, 10], [6, 4], [3, 10], [-2, 10], [0, 8]],
  },
  O: {
    width: 9,
    outline: [[2, 0], [9, 0], [9, 8], [7, 10], [-2, 10], [0, 8], [0, 2]],
    holes: [tallHole],
  },
  P: {
    width: 9,
    outline: [[0, 0], [3, 0], [3, 4], [9, 4], [9, 8], [7, 10], [-2, 10], [0, 8]],
    holes: [upperHole],
  },
  Q: {
    width: 9,
    outline: [[2, 0], [6, 0], [7, -2], [10, -2], [9, 0], [9, 8], [7, 10], [-2, 10], [0, 8], [0, 2]],
    holes: [tallHole],
  },
  R: {
    width: 9,
    outline: [[0, 0], [3, 0], [3, 4], [4.25, 4], [7, 0], [10, 0], [7.2, 4], [9, 4], [9, 8], [7, 10], [-2, 10], [0, 8]],
    holes: [upperHole],
  },
  S: {
    width: 9,
    hasSquareCorner: true,
    outline: [[0, 0], [7, 0], [9, 2], [9, 6], [3, 6], [3, 8], [9, 8], [9, 10], [-2, 10], [0, 8], [0, 4], [6, 4], [6, 2], [0, 2]],
  },
  T: {
    width: 10,
    hasSquareCorner: true,
    outline: [[3, 0], [6, 0], [6, 8], [10, 8], [10, 10], [-2, 10], [0, 8], [3, 8]],
  },
  U: {
    width: 9,
    hasSquareCorner: true,
    outline: [[2, 0], [9, 0], [9, 10], [6, 10], [6, 2], [3, 2], [3, 10], [-2, 10], [0, 8], [0, 2]],
  },
  V: {
    width: 9.5,
    hasSquareCorner: true,
    outline: [[3, 0], [6, 0], [9.5, 10], [6.5, 10], [4.6, 4], [3, 10], [-2, 10], [0, 8]],
  },
  W: {
    width: 12,
    hasSquareCorner: true,
    outline: [[0, 0], [3, 0], [6, 4], [9, 0], [12, 0], [12, 10], [9, 10], [9, 4], [6, 7.5], [3, 4], [3, 10], [-2, 10], [0, 8]],
  },
  X: {
    width: 9.5,
    hasSquareCorner: true,
    outline: [[-0.5, 0], [2.7, 0], [4.5, 3.4], [6.3, 0], [9.5, 0], [6.3, 5], [9.5, 10], [6.3, 10], [4.5, 6.6], [2.9, 10], [-2, 10], [0.6, 8], [2.7, 5]],
  },
  Y: {
    width: 9,
    hasSquareCorner: true,
    outline: [[3, 0], [6, 0], [6, 4], [7, 4], [9, 6], [9, 10], [6, 10], [6, 6], [3, 6], [3, 10], [-2, 10], [0, 8], [0, 4], [3, 4]],
  },
  Z: {
    width: 9,
    hasSquareCorner: true,
    outline: [[0, 0], [9, 0], [9, 2], [4.2, 2], [9, 7.5], [9, 10], [-2, 10], [0, 8], [4.8, 8], [0, 2.5]],
  },
};

const numbers = {
  0: {
    width: 9,
    outline: [[2, 0], [7, 0], [9, 2], [9, 8], [7, 10], [2, 10], [0, 8], [0, 2]],
    holes: [tallHole],
  },
  1: {
    width: 5,
    hasSquareCorner: true,
    outline: [[2, 0], [5, 0], [5, 10], [-2, 10], [0, 8], [2, 8]],
  },
  2: {
    width: 9,
    outline: [[0, 0], [9, 0], [9, 2], [3, 2], [3, 4], [7, 4], [9, 6], [9, 8], [7, 10], [-2, 10], [0, 8], [6, 8], [6, 6], [2, 6], [0, 4]],
  },
  3: {
    width: 9,
    outline: [[0, 0], [7, 0], [9, 2], [9, 4], [8, 5], [9, 6], [9, 8], [7, 10], [-2, 10], [0, 8], [6, 8], [6, 6], [2, 6], [2, 4], [6, 4], [6, 2], [0, 2]],
  },
  4: {
    width: 9,
    hasSquareCorner: true,
    outline: [[6, 0], [9, 0], [9, 10], [6, 10], [6, 6], [3, 6], [3, 10], [-2, 10], [0, 8], [0, 4], [6, 4]],
  },
  5: {
    width: 9,
    outline: [[0, 0], [7, 0], [9, 2], [9, 6], [3, 6], [3, 8], [8, 8], [8, 10], [0, 10], [0, 4], [6, 4], [6, 2], [0, 2]],
  },
  6: {
    width: 9,
    outline: [[2, 0], [7, 0], [9, 2], [9, 6], [3, 6], [3, 8], [8, 8], [8, 10], [2, 10], [0, 8], [0, 2]],
    holes: [lowerHole],
  },
  7: {
    width: 9,
    hasSquareCorner: true,
    outline: [[2, 0], [5.2, 0], [9, 8], [9, 10], [-2, 10], [0, 8], [5.8, 8]],
  },
  8: {
    width: 9,
    outline: [[2, 0], [7, 0], [9, 2], [9, 4], [8, 5], [9, 6], [9, 8], [7, 10], [2, 10], [0, 8], [0, 6], [1, 5], [0, 4], [0, 2]],
    holes: [upperHole, lowerHole],
  },
  9: {
    width: 9,
    outline: [[1, 0], [7, 0], [9, 2], [9, 8], [7, 10], [2, 10], [0, 8], [0, 4], [6, 4], [6, 2], [1, 2]],
    holes: [upperHole],
  },
};

function addShape(path, points) {
  points.forEach(([x, y], index) => {
    const slantedX = (x + y * slant) * unitsPerSquare;
    const scaledY = y * unitsPerSquare;
    if (index === 0) {
      path.moveTo(slantedX, scaledY);
    } else {
      path.lineTo(slantedX, scaledY);
    }
  });
  path.close();
}

function createGlyph(character, { width, outline, holes = [], hasSquareCorner = false }) {
  const path = new opentype.Path();
  addShape(path, outline);
  // A shape drawn in the opposite direction cuts a hole instead of filling
  holes.forEach((hole) => addShape(path, hole.toReversed()));

  const gap = hasSquareCorner ? gapAfterSquareCorner : gapAfterCutCorner;
  return new opentype.Glyph({
    name: character,
    unicode: character.charCodeAt(0),
    advanceWidth: Math.round((width + gap) * unitsPerSquare),
    path,
  });
}

const letterGlyphs = Object.entries(letters).map(([letter, shape]) => {
  const glyph = createGlyph(letter, shape);
  // The font only has capitals, so lowercase text shows them too
  glyph.addUnicode(letter.toLowerCase().charCodeAt(0));
  return glyph;
});
const numberGlyphs = Object.entries(numbers).map(([number, shape]) => createGlyph(number, shape));

// Every font file must start with a glyph for missing characters
const missingGlyph = new opentype.Glyph({
  name: '.notdef',
  advanceWidth: spaceWidth * unitsPerSquare,
  path: new opentype.Path(),
});
const spaceGlyph = new opentype.Glyph({
  name: 'space',
  unicode: ' '.charCodeAt(0),
  advanceWidth: spaceWidth * unitsPerSquare,
  path: new opentype.Path(),
});

const font = new opentype.Font({
  familyName: 'Athletic',
  styleName: 'Regular',
  unitsPerEm: 1000,
  ascender: spaceAboveBaseline,
  descender: -spaceBelowBaseline,
  // Windows reads its own copy of the two values above
  tables: { os2: { usWinAscent: spaceAboveBaseline, usWinDescent: spaceBelowBaseline } },
  glyphs: [missingGlyph, spaceGlyph, ...numberGlyphs, ...letterGlyphs],
});

mkdirSync(new URL('.', outputFile), { recursive: true });
writeFileSync(outputFile, Buffer.from(font.toArrayBuffer()));
console.log('Built src/fonts/athletic.otf');
