import { ICON_VIEWBOX, iconPaths } from "./iconPaths";

/**
 * Feature icons. The outlines are traced from the supplied design (tools/trace_icons.py), so they are the artwork
 * itself, not a redraw. Each one is centred on the ring and drawn at the ring's full size; colour follows `currentColor`.
 */
function Icon({ d }: { readonly d: string }) {
  return (
    <svg viewBox={ICON_VIEWBOX} fill="currentColor" fillRule="nonzero" focusable={false}>
      {/* the thin gold ring, drawn here so its weight can be fractional like the design's */}
      <circle className="feature__ring" r="36.2" fill="none" />
      <path d={d} />
    </svg>
  );
}

export const LeafIcon = () => <Icon d={iconPaths.leaf} />;
export const MortarIcon = () => <Icon d={iconPaths.mortar} />;
export const ChilliIcon = () => <Icon d={iconPaths.chilli} />;
