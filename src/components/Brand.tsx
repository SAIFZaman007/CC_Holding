import emblemDesktop from "../assets/art/emblem-d.webp";
import emblemMobile from "../assets/art/emblem-m.webp";
import { brand } from "../content";
import "./Brand.css";

/** Same condition as the desktop layout in Layout.css, so only one logo image is downloaded. */
const DESKTOP = "(min-aspect-ratio: 23/20) and (min-width: 640px)";

export function Brand() {
  return (
    <header className="brand">
      <picture>
        <source media={DESKTOP} srcSet={emblemDesktop} />
        <img className="brand__emblem" src={emblemMobile} alt="" width={434} height={440} decoding="async" fetchPriority="high" />
      </picture>
      <p className="brand__wordmark">{brand.name}</p>
      <p className="brand__tagline">
        <span>{brand.tagline}</span>
      </p>
    </header>
  );
}
