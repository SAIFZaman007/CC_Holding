/** Small decorative SVGs from the design. All are hidden from assistive technology. */

/** Three short rays either side of "Rich." */
export function Rays({ side }: { side: "left" | "right" }) {
  const flip = side === "right";
  return (
    <svg className={`rays rays--${side}`} viewBox="0 0 34 54" aria-hidden="true" focusable="false">
      <g
        fill="none"
        stroke="currentColor"
        strokeWidth="3.2"
        strokeLinecap="round"
        transform={flip ? "translate(34 0) scale(-1 1)" : undefined}
      >
        <path d="M15 2 31 13" />
        <path d="M2 27h26" />
        <path d="M15 52 31 41" />
      </g>
    </svg>
  );
}

/**
 * Gold frame: straight top and bottom, sides pulled in by concave quarter-circle corners,
 * a small tick through each side and a four-point star beside it. Drawn at 519x90 (the design size).
 */
export function NoticeFrame() {
  const star = "M0-11.500Q2-2 11.500 0Q2 2 0 11.500Q-2 2-11.500 0Q-2-2 0-11.500Z";
  return (
    <svg className="notice__frame" viewBox="0 0 519 90" aria-hidden="true" focusable="false">
      <g className="notice__line" fill="none" stroke="currentColor" strokeLinecap="round">
        <path d="M17 0H502A17 17 0 0 0 519 17V73A17 17 0 0 0 502 90H17A17 17 0 0 0 0 73V17A17 17 0 0 0 17 0Z" />
        <path d="M-9 45H12M507 45H528" />
      </g>
      <g transform="translate(40 45)">
        <path className="notice__star" d={star} fill="currentColor" />
      </g>
      <g transform="translate(479 45)">
        <path className="notice__star" d={star} fill="currentColor" />
      </g>
    </svg>
  );
}
