import { motion, useReducedMotion } from 'motion/react';
import { categories } from '../moves.js';

const brightGlow = '0 0 6px #d93a53ff, 0 0 16px #d93a53ff';
const dimGlow = '0 0 4px #d93a5380, 0 0 10px #d93a5340';

// The kinds of moves, as text you can click. The active one glows.
export function CategoryPicker({ activeCategory, onCategoryChange }) {
  return (
    <fieldset className="flex flex-wrap gap-x-3.5 gap-y-2">
      <legend className="sr-only">Move category</legend>

      {categories.map((category) => {
        const isActive = category === activeCategory;
        const textColor = isActive ? 'text-white' : 'text-moves-hint hover:text-moves-text';
        const lineWidth = isActive ? 'scale-x-100' : 'scale-x-0';

        return (
          <label
            key={category}
            className={`group relative cursor-pointer font-athletic text-[15px] leading-none has-focus-visible:outline-2 has-focus-visible:outline-offset-2 has-focus-visible:outline-white ${textColor}`}
          >
            {/* sr-only hides the radio's circle, but the keyboard can still reach it */}
            <input
              type="radio"
              name="category"
              checked={isActive}
              onChange={() => onCategoryChange(category)}
              className="sr-only"
            />
            {isActive ? <GlowingText text={category} /> : category}

            {/* The line under the text, which grows from the left on hover */}
            <span
              aria-hidden="true"
              className={`absolute inset-x-0 -bottom-1 h-px origin-left bg-tab-arrow [transition:scale_0.2s_ease-out] group-hover:scale-x-100 ${lineWidth}`}
            />
          </label>
        );
      })}
    </fieldset>
  );
}

// Text with a glow that goes from bright to slightly dim and back
function GlowingText({ text }) {
  // For people who ask their system for less motion, the glow stays bright
  const prefersReducedMotion = useReducedMotion();
  const fadingGlow = { textShadow: dimGlow };

  return (
    <motion.span
      initial={{ textShadow: brightGlow }}
      animate={prefersReducedMotion ? undefined : fadingGlow}
      transition={{ duration: 1.2, ease: 'easeInOut', repeat: Infinity, repeatType: 'reverse' }}
    >
      {text}
    </motion.span>
  );
}
