import { ActionButton } from './ActionButton.jsx';

export function TopBar({ stance, isPlaying, onFlipStance }) {
  const bracketStyle = 'absolute size-3.5 border-bracket';

  return (
    // pointer-events-auto makes the bar clickable (App.jsx turns clicks off around it)
    <section className="pointer-events-auto relative flex grow items-end gap-6 border border-panel-line bg-panel px-6 py-5">
      {/* The four corner brackets */}
      <span className={`${bracketStyle} -top-1.5 -left-px border-t-2 border-l-2`} />
      <span className={`${bracketStyle} -top-1.5 -right-px border-t-2 border-r-2`} />
      <span className={`${bracketStyle} -bottom-1.5 -left-px border-b-2 border-l-2`} />
      <span className={`${bracketStyle} -right-px -bottom-1.5 border-r-2 border-b-2`} />

      {/* The fixed width fits the longest stance, so the buttons stay put when it changes */}
      <div className="mr-3 w-64 shrink-0">
        <p className="font-body text-[20.5px] leading-tight text-label">Fighter A stance</p>
        <p className="font-athletic text-[38px] leading-none text-heading">
          {stance}
        </p>
      </div>

      {/* Flipping during a combo would cut a move off halfway */}
      <ActionButton
        icon="⇄"
        label="Flip Stance"
        onClick={onFlipStance}
        isDisabled={isPlaying}
      />
      <ActionButton icon="+" label="Create Opponent" isDashed />
    </section>
  );
}
