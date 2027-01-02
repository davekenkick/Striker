import { motion } from 'motion/react';

const sequenceLayout = 'flex items-center gap-3 py-2 pr-4.5 pl-2';

// One move. In the sequence it has a number, under its category it doesn't.
export function MoveButton({ name, number, ...buttonProps }) {
  const hasNumber = number !== undefined;
  const layout = hasNumber ? sequenceLayout : 'px-5.5 py-1.5';

  return (
    <motion.button
      type="button"
      draggable
      className={`cursor-grab border border-move-line bg-move text-[18px] font-semibold hover:bg-move-hover focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-white ${layout}`}
      {...buttonProps}
    >
      {hasNumber && <MoveNumber number={number} />}
      {name}
    </motion.button>
  );
}

// The faded copy that shows where the dragged move will land
export function MovePreview({ name, number }) {
  return (
    <div
      className={`pointer-events-none animate-preview-in border border-dashed border-move-line text-[18px] font-semibold text-move-preview ${sequenceLayout}`}
    >
      <MoveNumber number={number} isFaded />
      {name}
    </div>
  );
}

function MoveNumber({ number, isFaded = false }) {
  const opacity = isFaded ? 'opacity-50' : 'opacity-100';

  return (
    // The clip-path cuts off the top right and bottom left corners
    <span
      className={`grid size-7 place-items-center bg-moves-red [clip-path:polygon(0_0,78%_0,100%_22%,100%_100%,22%_100%,0_78%)] ${opacity}`}
    >
      {number}
    </span>
  );
}
