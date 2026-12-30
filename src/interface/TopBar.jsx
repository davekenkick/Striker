import { ActionButton } from './ActionButton.jsx';

export function TopBar({ stance, onFlipStance }) {
  const bracketStyle = 'absolute size-3.5 border-bracket';

  return (
    // pointer-events-auto makes the bar clickable (App.jsx turns clicks off around it)
    <section className="pointer-events-auto relative mt-5 flex items-end gap-10 border border-panel-line bg-panel px-6 py-5">
      {/* The four corner brackets */}
      <span className={`${bracketStyle} -top-1.5 -left-px border-t-2 border-l-2`} />
      <span className={`${bracketStyle} -top-1.5 -right-px border-t-2 border-r-2`} />
      <span className={`${bracketStyle} -bottom-1.5 -left-px border-b-2 border-l-2`} />
      <span className={`${bracketStyle} -right-px -bottom-1.5 border-r-2 border-b-2`} />

      <div className="mr-3">
        <p className="font-body text-[20.5px] leading-tight text-label">Fighter A stance</p>
        <p className="font-heading text-[38px] leading-none font-bold text-heading uppercase">
          {stance}
        </p>
      </div>

      <ActionButton icon="⇄" label="Flip Stance" onClick={onFlipStance} />
      <ActionButton icon="+" label="Create Opponent" isDashed />
    </section>
  );
}
