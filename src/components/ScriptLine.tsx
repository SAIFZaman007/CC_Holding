import { headline } from "../content";
import { scriptDesktop, scriptMobile, type ScriptArt } from "./scriptPaths";
import "./ScriptLine.css";

/**
 * "It's almost here!" is hand-drawn brush lettering, so it is drawn as vector outlines traced from the design
 * (see tools/trace_script.py) rather than set in a font. The words stay in the DOM for screen readers and search.
 */
function Art({ art, id, className }: { art: ScriptArt; id: string; className: string }) {
  return (
    <svg className={className} viewBox={`0 0 ${String(art.w)} ${String(art.h)}`} aria-hidden="true" focusable="false">
      <defs>
        <linearGradient id={id} x1="0" y1="0" x2="1" y2="0.35">
          <stop offset="0" stopColor="var(--c-script-a)" />
          <stop offset="1" stopColor="var(--c-script-b)" />
        </linearGradient>
      </defs>
      <path d={art.d} fill={`url(#${id})`} fillRule="evenodd" />
    </svg>
  );
}

export function ScriptLine() {
  return (
    <p className="script">
      <span className="script__text">{headline.script}</span>
      <Art art={scriptMobile} id="script-m" className="script__art script__art--mobile" />
      <Art art={scriptDesktop} id="script-d" className="script__art script__art--desktop" />
    </p>
  );
}
