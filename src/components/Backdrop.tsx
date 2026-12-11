import "./Backdrop.css";

/** Decorative photography (leaves, steam, bowl, spices). Which layers show depends on the layout: see Backdrop.css. */
export function Backdrop() {
  return (
    <div className="backdrop" aria-hidden="true">
      <span className="art art--cloth" />
      <span className="art art--leaves" />
      <span className="art art--trunk" />
      <span className="art art--steam" />
      <span className="art art--right" />
      <span className="art art--bowl" />
      <span className="art art--floor" />
      <span className="art art--corner" />
    </div>
  );
}
