import { useRef, useState } from 'react';
import { MotionConfig } from 'motion/react';
import { moves } from '../moves.js';
import { CategoryPicker } from './CategoryPicker.jsx';
import { MoveButton } from './MoveButton.jsx';
import { MoveSequence } from './MoveSequence.jsx';

// The bottom panel, where you put moves in order
export function MovesPanel({ sequence, isPlaying, onSequenceChange, onPlay }) {
  const [isOpen, setIsOpen] = useState(true);
  const [activeCategory, setActiveCategory] = useState('Punches');
  const [draggedMove, setDraggedMove] = useState(null);
  // Where the dragged move would land, or null when it isn't over the drop area
  const [previewIndex, setPreviewIndex] = useState(null);
  const nextMoveId = useRef(1);
  const liftTimer = useRef(null);

  // The id tells two moves with the same name apart
  function createMove(name) {
    const move = { id: nextMoveId.current, name };
    nextMoveId.current += 1;
    return move;
  }

  function addMove(name) {
    onSequenceChange([...sequence, createMove(name)]);
  }

  function removeMove(removedMove) {
    onSequenceChange(sequence.filter((move) => move.id !== removedMove.id));
  }

  function clearSequence() {
    onSequenceChange([]);
  }

  function startDrag(event, move) {
    event.dataTransfer.setData('text/plain', move.name);

    // Waits a moment, because the browser cancels a drag if its button is hidden right away
    liftTimer.current = setTimeout(() => {
      setDraggedMove(move);

      const index = sequence.indexOf(move);
      const isInSequence = index !== -1;
      if (isInSequence) setPreviewIndex(index);
    }, 0);
  }

  function dropMove() {
    const newSequence = sequence.filter((move) => move.id !== draggedMove.id);
    newSequence.splice(previewIndex, 0, draggedMove);

    onSequenceChange(newSequence);
    setDraggedMove(null);
    setPreviewIndex(null);
  }

  // Runs after every drag. If the move wasn't dropped, everything slides back.
  function endDrag() {
    clearTimeout(liftTimer.current);
    setDraggedMove(null);
    setPreviewIndex(null);
  }

  const categoryMoves = Object.keys(moves).filter(
    (name) => moves[name].category === activeCategory,
  );

  // When closed, only the 32px tall tab shows
  const panelPosition = isOpen ? 'translate-y-0' : 'translate-y-[calc(100%-32px)]';
  const bodyVisibility = isOpen ? 'visible' : 'invisible';
  const contentOpacity = isPlaying ? 'opacity-50' : 'opacity-100';
  const bracketStyle = 'absolute -top-1 size-4 border-t-2 border-moves-text';

  return (
    // pointer-events-none lets the mouse reach the 3D view on either side of the tab
    <div
      className={`moves-panel pointer-events-none fixed inset-x-0 bottom-0 font-body leading-[normal] text-white [transition:translate_0.25s_ease-out] ${panelPosition}`}
    >
      <PanelTab isOpen={isOpen} onClick={() => setIsOpen(!isOpen)} />

      <div
        className={`pointer-events-auto relative flex flex-col gap-3.5 border-t border-moves-line bg-moves-panel px-6 py-3 [transition:visibility_0.25s] ${bodyVisibility}`}
      >
        {/* The two corner brackets */}
        <span className={`${bracketStyle} left-0 border-l-2`} />
        <span className={`${bracketStyle} right-0 border-r-2`} />

        {/* inert blocks clicks, drags and the keyboard, which locks the sequence while it plays */}
        <div
          inert={isPlaying}
          className={`flex flex-col gap-2 [transition:opacity_0.2s] ${contentOpacity}`}
        >
          <h2 className="border border-moves-line p-1.5 text-center font-athletic text-[24px] leading-none">
            Moves
          </h2>

          {/* The moves to pick from on the left, the sequence on the right */}
          <div className="flex min-h-[180px] gap-2">
            <div className="w-[34%] border border-moves-line px-3.5 py-3">
              <CategoryPicker
                activeCategory={activeCategory}
                onCategoryChange={setActiveCategory}
              />

              <div className="mt-3.5 flex flex-wrap gap-2.5">
                {categoryMoves.length === 0 && (
                  <span className="text-[16px] text-moves-hint">No moves here yet</span>
                )}

                {categoryMoves.map((name) => (
                  <MoveButton
                    key={name}
                    name={name}
                    onClick={() => addMove(name)}
                    onDragStart={(event) => startDrag(event, createMove(name))}
                    onDragEnd={endDrag}
                  />
                ))}
              </div>
            </div>

            {/* reducedMotion="user" turns off sliding for people who ask their system for less motion */}
            <MotionConfig reducedMotion="user" transition={{ duration: 0.2, ease: 'easeOut' }}>
              <MoveSequence
                sequence={sequence}
                draggedMove={draggedMove}
                previewIndex={previewIndex}
                onPlay={onPlay}
                onRemoveMove={removeMove}
                onClear={clearSequence}
                onDragStart={startDrag}
                onDragEnd={endDrag}
                onShowPreview={setPreviewIndex}
                onHidePreview={() => setPreviewIndex(null)}
                onDrop={dropMove}
              />
            </MotionConfig>
          </div>
        </div>
      </div>
    </div>
  );
}

// The red tab that opens and closes the panel
function PanelTab({ isOpen, onClick }) {
  // The arrow points at where the panel will go, and nudges that way on hover
  const arrowDirection = isOpen
    ? 'rotate-180 group-hover:translate-y-0.5'
    : 'group-hover:-translate-y-0.5';

  return (
    <div className="flex h-8 justify-center">
      {/* The red is a gradient, so hover can shrink it to a thin line.
          The clip-path slants the sides. */}
      <button
        type="button"
        aria-label="Toggle moves panel"
        aria-expanded={isOpen}
        onClick={onClick}
        className="group pointer-events-auto grid h-8 w-[76px] cursor-pointer place-items-center bg-tab bg-linear-to-b from-moves-red to-moves-red bg-size-[100%_100%] bg-top bg-no-repeat text-[20px] leading-none [clip-path:polygon(10px_0,calc(100%-10px)_0,100%_100%,0_100%)] [transition:background-size_0.18s_ease-out,color_0.18s] hover:bg-size-[100%_3px] hover:text-tab-arrow active:bg-tab-pressed"
      >
        <span
          aria-hidden="true"
          className={`block [transition:translate_0.2s,rotate_0.2s] group-focus-visible:outline-2 group-focus-visible:outline-white ${arrowDirection}`}
        >
          ▲
        </span>
      </button>
    </div>
  );
}
