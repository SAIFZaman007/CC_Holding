/** All visible copy lives here, so the page can be re-worded (or localised) without touching the components. */

export const brand = {
  name: "Curry Crafted",
  /** The wordmark is two-tone: emerald first word, gold second word. */
  nameParts: ["Curry", "Crafted"],
  tagline: "Crafted with passion",
} as const;

export const headline = {
  eyebrow: "Something",
  words: ["Bold.", "Rich.", "Unforgettable."],
  script: "It’s almost here!",
} as const;

export const notice = {
  lead: "A new curry experience",
  main: "Coming soon",
} as const;

export type FeatureIcon = "leaf" | "mortar" | "chilli";

export interface Feature {
  id: string;
  icon: FeatureIcon;
  /** Shown on two lines, as in the design. */
  lines: readonly [string, string];
}

export const features: readonly Feature[] = [
  { id: "ingredients", icon: "leaf", lines: ["Authentic", "Ingredients"] },
  { id: "slow-cooked", icon: "mortar", lines: ["Slow cooked", "Perfection"] },
  { id: "flavour", icon: "chilli", lines: ["Flavours that", "Stay with you"] },
];
