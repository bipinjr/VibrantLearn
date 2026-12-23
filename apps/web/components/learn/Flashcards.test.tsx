import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { Flashcards } from "./Flashcards";

const CARDS = [
  { front: "A?", back: "a" },
  { front: "B?", back: "b" },
  { front: "C?", back: "c" },
];
const press = (name: string) => fireEvent.click(screen.getByRole("button", { name }));

describe("flashcards", () => {
  afterEach(cleanup);

  it("shows the cards marked Again first next time", async () => {
    const onReview = vi.fn();
    render(<Flashcards cards={CARDS} onReview={onReview} />);
    press("Know it");
    await screen.findByText("Card 2 of 3");
    press("Again");
    await screen.findByText("Card 3 of 3");
    press("Know it");
    fireEvent.click(await screen.findByRole("button", { name: /Go again/ }));
    expect(screen.getByRole("button", { name: /^B\?/ })).toBeInTheDocument();
    expect(onReview.mock.calls).toEqual([[0, true], [1, false], [2, true]]); // every card counts for rewards
  });
});
