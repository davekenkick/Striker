import { Fragment, useRef } from 'react';
import { MoveButton, MovePreview } from './MoveButton.jsx';

// The drop area with the moves in order. previewIndex is where the dragged move
// would land, or null when it isn't over the drop area.
export function MoveSequence({
  sequence,
  draggedMove,
  previewIndex,
  onPlay,
  onRemoveMove,
  onClear,
  onDragStart,
  onDragEnd,
  onShowPreview,
  onHidePreview,
  onDrop,
}) {
  const sequenceRef = useRef(null);
  const isDraggedOver = previewIndex !== null;
  const visibleMoves = sequence.filter((move) => move.id !== draggedMove?.id);
  const isEmpty = visibleMoves.length === 0 && !isDraggedOver;
  const background = isDraggedOver ? 'bg-drop-area-over' : 'bg-drop-area';
  const buttonStyle =
    'cursor-pointer border px-3.5 py-1.5 text-[16px] font-semibold focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-white';

  const preview = isDraggedOver && (
    <MovePreview name={draggedMove.name} number={previewIndex + 1} />
  );

  // The browser only allows a drop if both dragenter and dragover accept it
  function handleDragEnter(event) {
    if (draggedMove) event.preventDefault();
  }

  function handleDragOver(event) {
    if (!draggedMove) return;
    event.preventDefault();
    onShowPreview(findInsertIndex(event, sequenceRef.current));
  }

  function handleDragLeave(event) {
    // Also fires when the mouse moves onto something inside the drop area
    const isStillInside = event.currentTarget.contains(event.relatedTarget);
    if (!draggedMove || isStillInside) return;
    onHidePreview();
  }

  function handleDrop(event) {
    if (!draggedMove) return;
    event.preventDefault();
    onDrop();
  }

  return (
    <div
      onDragEnter={handleDragEnter}
      onDragOver={handleDragOver}
      onDragLeave={handleDragLeave}
      onDrop={handleDrop}
      className={`flex flex-1 flex-col border border-dashed border-move-line p-2 [transition:background_0.2s] ${background}`}
    >
      <div className="flex gap-2.5 self-end">
        <button
          type="button"
          onClick={onPlay}
          disabled={sequence.length === 0}
          className={`border-moves-red bg-moves-red text-white hover:border-white disabled:pointer-events-none disabled:opacity-50 ${buttonStyle}`}
        >
          Play
        </button>
        <button
          type="button"
          onClick={onClear}
          className={`border-moves-line bg-moves-panel text-moves-text hover:border-moves-text ${buttonStyle}`}
        >
          Clear sequence
        </button>
      </div>

      {/* The min height fits one row, so the panel doesn't grow when the first move is added */}
      <div
        ref={sequenceRef}
        className="relative flex min-h-[62px] flex-1 flex-wrap content-center items-center justify-center gap-3 px-1.5 py-2"
      >
        {isEmpty && <span className="text-[18px] text-moves-text">Drag moves here</span>}

        {sequence.map((move) => {
          const isDragged = move.id === draggedMove?.id;
          const index = visibleMoves.indexOf(move);
          const isAfterPreview = isDraggedOver && index >= previewIndex;
          const number = isAfterPreview ? index + 2 : index + 1;

          return (
            <Fragment key={move.id}>
              {!isDragged && index === previewIndex && preview}
              {/* The dragged move is only hidden, because removing it would end the drag */}
              <MoveButton
                name={move.name}
                number={number}
                hidden={isDragged}
                layout
                initial={{ scale: 1.08 }}
                animate={{ scale: isDragged ? 1.08 : 1 }}
                aria-label={`Remove ${move.name}`}
                onClick={() => onRemoveMove(move)}
                onDragStart={(event) => onDragStart(event, move)}
                onDragEnd={onDragEnd}
              />
            </Fragment>
          );
        })}

        {previewIndex === visibleMoves.length && preview}
      </div>

      <p className="h-[22px] text-center text-[15px] leading-[22px] text-moves-hint">
        {sequence.length > 0 && 'Drag to reorder, tap to remove'}
      </p>
    </div>
  );
}

// Finds which move the mouse is in front of, including on wrapped rows
function findInsertIndex(event, sequenceElement) {
  // Leaves out the dragged move, which is hidden
  const buttons = [...sequenceElement.querySelectorAll('button:not([hidden])')];
  if (buttons.length === 0) return 0;

  const sequenceBox = sequenceElement.getBoundingClientRect();
  const mouseX = event.clientX - sequenceBox.left;
  const mouseY = event.clientY - sequenceBox.top;
  const firstRowBottom = buttons[0].offsetTop + buttons[0].offsetHeight;

  const index = buttons.findIndex((button) => {
    const top = button.offsetTop;
    const bottom = top + button.offsetHeight;
    const middle = button.offsetLeft + button.offsetWidth / 2;

    const mouseIsOnEarlierRow = top > firstRowBottom && mouseY < top;
    const mouseIsLeftOfMove = mouseY <= bottom && mouseX < middle;
    return mouseIsOnEarlierRow || mouseIsLeftOfMove;
  });

  return index === -1 ? buttons.length : index;
}
