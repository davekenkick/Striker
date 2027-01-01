// A red button with an icon. isDashed gives it a dashed border.
export function ActionButton({ icon, label, onClick, isDashed = false, isDisabled = false }) {
  const borderStyle = isDashed ? 'border-dashed' : 'border-solid';

  return (
    <button
      type="button"
      onClick={onClick}
      disabled={isDisabled}
      className={`group relative flex h-14 cursor-pointer items-center gap-3.5 overflow-hidden border border-accent-line bg-accent/12 pr-24 pl-2.5 font-inter text-[17px] font-semibold whitespace-nowrap text-white hover:border-white hover:bg-panel focus-visible:border-white focus-visible:bg-panel focus-visible:outline-hidden disabled:pointer-events-none disabled:opacity-50 ${borderStyle}`}
    >
      {/* The stripes that slide in on hover. The pr-24 above leaves room for them */}
      <span
        aria-hidden="true"
        className="absolute inset-y-0 right-0 w-[90px] translate-x-5 bg-stripes opacity-0 transition duration-120 [clip-path:polygon(40px_0,100%_0,100%_100%,0_100%)] group-hover:translate-x-0 group-hover:opacity-100 group-focus-visible:translate-x-0 group-focus-visible:opacity-100"
      />

      {/* The clip-path cuts off the top right and bottom left corners */}
      <span
        aria-hidden="true"
        className="flex size-8 shrink-0 items-center justify-center bg-accent font-sans text-2xl leading-none [clip-path:polygon(0_0,75%_0,100%_25%,100%_100%,25%_100%,0_75%)]"
      >
        {icon}
      </span>
      {label}
    </button>
  );
}
