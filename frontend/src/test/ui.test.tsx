import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it } from "vitest";
import { categoryOf } from "../lib";
import { ScoreBadge, ScoreBar, SkillChip } from "../components/ui";
import Algorithm from "../pages/Algorithm";

describe("categoryOf", () => {
  it("classifies scores with the same thresholds as the backend", () => {
    expect(categoryOf(70)).toBe("high");
    expect(categoryOf(69.9)).toBe("review");
    expect(categoryOf(45)).toBe("review");
    expect(categoryOf(44.9)).toBe("low");
  });
});

describe("components", () => {
  it("ScoreBadge shows the score to one decimal", () => {
    render(<ScoreBadge score={82.46} />);
    expect(screen.getByText("82.5")).toBeInTheDocument();
  });
  it("ScoreBar clamps the width between 0 and 100", () => {
    render(<ScoreBar label="Skills" value={140} />);
    const bar = screen.getByRole("progressbar", { name: "Skills" });
    expect((bar.firstChild as HTMLElement).style.width).toBe("100%");
  });
  it("SkillChip calls onRemove", () => {
    let removed = false;
    render(<SkillChip onRemove={() => (removed = true)}>Python</SkillChip>);
    screen.getByRole("button", { name: /remove python/i }).click();
    expect(removed).toBe(true);
  });
  it("Algorithm page documents the weights and limitations", () => {
    render(<MemoryRouter><Algorithm /></MemoryRouter>);
    expect(screen.getByText(/0.40·Skills/)).toBeInTheDocument();
    expect(screen.getByText("Limitations")).toBeInTheDocument();
  });
});
