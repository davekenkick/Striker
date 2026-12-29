// A red button with an icon. isDashed gives it a dashed border.
export function ActionButton({ icon, label, isDashed = false }) {
  const borderStyle = isDashed ? 'border-dashed' : 'border-solid';

  return (
    <button
      type="button"
      className={`flex h-14 cursor-pointer items-center gap-3.5 border border-accent-line bg-accent/12 pr-5 pl-2.5 font-body text-[21.5px] font-semibold text-white hover:bg-accent/30 ${borderStyle}`}
    >
      {/* The clip-path cuts off the top right and bottom left corners */}
      <span
        aria-hidden="true"
        className="flex size-8 items-center justify-center bg-accent font-sans text-2xl leading-none [clip-path:polygon(0_0,75%_0,100%_25%,100%_100%,25%_100%,0_75%)]"
      >
        {icon}
      </span>
      {label}
    </button>
  );
}
