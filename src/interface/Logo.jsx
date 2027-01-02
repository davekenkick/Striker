import { Fragment, useState } from 'react';
import { motion, steps, useReducedMotion } from 'motion/react';

// The steps of the glitch. In each one, the red and blue copies move this many pixels
// to opposite sides, and only a slice of them shows. The last step hides them.
const glitchOffsets = [4, -6, 3, -4, 6, 0];
const glitchSlices = [
  'inset(0% 0% 55% 0%)',
  'inset(50% 0% 10% 0%)',
  'inset(20% 0% 30% 0%)',
  'inset(65% 0% 0% 0%)',
  'inset(5% 0% 70% 0%)',
  'inset(0% 0% 100% 0%)',
];
// Jumps from each step to the next instead of sliding. This has to be a list, because
// a single steps(1) would cover the whole glitch and freeze the slices on the first one.
const glitchJumps = glitchOffsets.map(() => steps(1));

// Glitches once when the app opens, and once each time the mouse enters it
export function Logo() {
  const [glitchCount, setGlitchCount] = useState(1);
  const prefersReducedMotion = useReducedMotion();

  return (
    // pointer-events-auto lets the logo notice the mouse (App.jsx turns that off around the bar)
    <h1
      onMouseEnter={() => setGlitchCount(glitchCount + 1)}
      className="pointer-events-auto relative isolate font-athletic text-4xl leading-none text-heading"
    >
      STRIKER

      {/* A new key replaces the copies, and new copies glitch as soon as they appear */}
      {!prefersReducedMotion && (
        <Fragment key={glitchCount}>
          <GlitchCopy textColor="text-glitch-red" direction={-1} />
          <GlitchCopy textColor="text-glitch-blue" direction={1} />
        </Fragment>
      )}
    </h1>
  );
}

// A colored copy behind the logo. direction is 1, or -1 to move the opposite way.
function GlitchCopy({ textColor, direction }) {
  return (
    <motion.span
      aria-hidden="true"
      animate={{ x: glitchOffsets.map((offset) => offset * direction), clipPath: glitchSlices }}
      transition={{ duration: 0.4, ease: glitchJumps }}
      className={`pointer-events-none absolute inset-0 -z-10 ${textColor}`}
    >
      STRIKER
    </motion.span>
  );
}
