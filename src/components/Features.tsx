import { features, type FeatureIcon } from "../content";
import { ChilliIcon, LeafIcon, MortarIcon } from "./icons";
import "./Features.css";

const ICONS: Record<FeatureIcon, () => React.JSX.Element> = {
  leaf: LeafIcon,
  mortar: MortarIcon,
  chilli: ChilliIcon,
};

export function Features() {
  return (
    <ul className="features" aria-label="What to expect">
      {features.map(({ id, icon, lines }) => {
        const Icon = ICONS[icon];
        return (
          <li className="feature" key={id}>
            <span className="feature__icon" aria-hidden="true">
              <Icon />
            </span>
            <span className="feature__text">
              <span>{lines[0]}</span> <span>{lines[1]}</span>
            </span>
          </li>
        );
      })}
    </ul>
  );
}
