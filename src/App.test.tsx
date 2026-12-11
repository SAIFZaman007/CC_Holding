import { render, screen, within } from "@testing-library/react";
import { App } from "./App";
import { brand, features, headline, notice } from "./content";

describe("<App />", () => {
  it("exposes the headline as a single h1 with the full sentence", () => {
    render(<App />);
    const h1 = screen.getByRole("heading", { level: 1 });
    expect(h1).toHaveTextContent(/something\s+bold\.\s+rich\.\s+unforgettable\./i);
  });

  it("shows the script line and the coming-soon notice", () => {
    render(<App />);
    expect(screen.getByText(headline.script)).toBeInTheDocument();
    expect(screen.getByText(notice.lead)).toBeInTheDocument();
    expect(screen.getByText(notice.main)).toBeInTheDocument();
  });

  it("reads the two-tone wordmark as the brand name", () => {
    const { container } = render(<App />);
    expect(container.querySelector(".brand__wordmark")).toHaveTextContent(brand.name);
  });

  it("lists every feature once", () => {
    render(<App />);
    const list = screen.getByRole("list", { name: /what to expect/i });
    const items = within(list).getAllByRole("listitem");
    expect(items).toHaveLength(features.length);
    for (const [i, feature] of features.entries()) {
      expect(items[i]).toHaveTextContent(new RegExp(feature.lines.join("\\s+"), "i"));
    }
  });

  it("has exactly one landmark, and decorative graphics are hidden from assistive tech", () => {
    const { container } = render(<App />);
    expect(screen.getAllByRole("main")).toHaveLength(1);
    expect(container.querySelector(".backdrop")).toHaveAttribute("aria-hidden", "true");
    for (const svg of container.querySelectorAll("svg")) {
      expect(svg.closest("[aria-hidden='true']")).not.toBeNull();
    }
    for (const img of container.querySelectorAll("img")) {
      expect(img).toHaveAttribute("alt", "");
    }
  });

  it("uses no inline styles, so a strict style-src 'self' CSP keeps working", () => {
    const { container } = render(<App />);
    expect(container.querySelectorAll("[style]")).toHaveLength(0);
  });
});
