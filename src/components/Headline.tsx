import { Fragment } from "react";
import { headline } from "../content";
import { Rays } from "./ornaments";
import { ScriptLine } from "./ScriptLine";
import "./Headline.css";

/** "Bold." -> cream "Bold" plus a gold full stop, as in the design. */
function Word({ text, index }: { text: string; index: number }) {
  const stop = text.endsWith(".");
  return (
    <span className={`headline__word headline__word--${String(index + 1)}`}>
      {index === 1 && <Rays side="left" />}
      <span className="headline__letters">{stop ? text.slice(0, -1) : text}</span>
      {stop && <span className="headline__stop">.</span>}
      {index === 1 && <Rays side="right" />}
    </span>
  );
}

export function Headline() {
  return (
    <div className="headline">
      <h1 className="headline__title">
        <span className="headline__eyebrow">{headline.eyebrow}</span>{" "}
        {headline.words.map((word, i) => (
          <Fragment key={word}>
            <Word text={word} index={i} />{" "}
          </Fragment>
        ))}
      </h1>
      <ScriptLine />
    </div>
  );
}
