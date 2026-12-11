import { brand, features, headline } from "./content";

describe("content", () => {
  it("keeps feature ids unique and every feature on two lines", () => {
    expect(new Set(features.map((f) => f.id)).size).toBe(features.length);
    for (const f of features) expect(f.lines).toHaveLength(2);
  });

  it("keeps the brand copy from the approved design", () => {
    expect(brand.name).toBe("Curry Crafted");
    expect(headline.words).toEqual(["Bold.", "Rich.", "Unforgettable."]);
  });
});
