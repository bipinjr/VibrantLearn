import { act, cleanup, fireEvent, render, screen } from "@testing-library/react";
import { afterEach, beforeEach, expect, it, vi } from "vitest";
import type { LiveClass } from "@/lib/api/classes";

const listClasses = vi.fn();
const setInterest = vi.fn();
const rateClass = vi.fn();
vi.mock("@/lib/api/classes", () => ({
  listClasses: () => listClasses(),
  setInterest: (...a: unknown[]) => setInterest(...a),
  rateClass: (...a: unknown[]) => rateClass(...a),
}));
vi.mock("@/lib/demo/store", () => ({ useDemo: () => ({ mode: "account", now: new Date("2026-12-24T10:00:00Z") }) }));
const t = (s: string, v?: Record<string, unknown>) => s.replace(/\{(\w+)\}/g, (_, k) => String(v?.[k]));
vi.mock("@/lib/i18n/context", () => ({ useUi: () => ({ t, lang: "en" }) }));
vi.mock("@/components/app/Page", () => ({
  Main: ({ children }: { children: React.ReactNode }) => <main>{children}</main>,
  PageHeader: ({ title }: { title: string }) => <h1>{title}</h1>,
  PageTransition: ({ children }: { children: React.ReactNode }) => <>{children}</>,
}));
const { default: ClassesPage } = await import("./page");

const cls = (over: Partial<LiveClass> = {}): LiveClass => ({
  id: "c1", subject: "Java", topic: "Inheritance", level: "all", teacher: "Ravi Sir", teacher_id: "t1", mine_teaching: false,
  starts_at: "2026-12-24T13:00:00Z", ends_at: "2026-12-24T14:00:00Z", duration_min: 60, phase: "upcoming", cancel_reason: null,
  interested: 4, min_students: 10, max_students: 40, mine_interested: false, position: null, seated: false, my_rating: null, for_you: false,
  ...over,
});
/** A promise the test settles by hand: the server hasn't answered yet. */
function pending<T>() {
  let ok!: (v: T) => void;
  let fail!: (e: unknown) => void;
  const p = new Promise<T>((a, b) => ((ok = a), (fail = b)));
  return { p, ok, fail };
}

beforeEach(() => vi.clearAllMocks());
afterEach(() => {
  cleanup();
  vi.useRealTimers();
});

it("marks you interested before the server answers, then shows your place in the queue", async () => {
  listClasses.mockResolvedValue([cls()]);
  const save = pending<{ interested: number; mine: boolean; position: number | null }>();
  setInterest.mockReturnValue(save.p);
  render(<ClassesPage />);
  fireEvent.click(await screen.findByRole("button", { name: "I'm interested" }));
  expect(screen.getByRole("button", { name: "Interested" })).toHaveAttribute("aria-pressed", "true");
  expect(screen.getByText(/5 interested/)).toBeInTheDocument();
  fireEvent.click(screen.getByRole("button", { name: "Interested" })); // a double tap
  expect(setInterest).toHaveBeenCalledTimes(1);
  await act(async () => save.ok({ interested: 7, mine: true, position: 7 }));
  expect(screen.getByText(/You're number 7 in the queue/)).toBeInTheDocument();
});

it("puts everything back and says so when the server refuses", async () => {
  listClasses.mockResolvedValue([cls({ mine_interested: true, interested: 6, position: 3 })]);
  const save = pending<never>();
  setInterest.mockReturnValue(save.p);
  render(<ClassesPage />);
  fireEvent.click(await screen.findByRole("button", { name: "Interested" }));
  expect(screen.getByRole("button", { name: "I'm interested" })).toBeInTheDocument();
  await act(async () => save.fail(new Error("offline")));
  expect(screen.getByRole("button", { name: "Interested" })).toBeInTheDocument();
  expect(screen.getByText(/You're number 3 in the queue/)).toBeInTheDocument();
  expect(screen.getByRole("alert")).toHaveTextContent("Couldn't save that. Try again.");
});

it("ignores a refresh that left before the tap", async () => {
  vi.useFakeTimers();
  listClasses.mockResolvedValueOnce([cls()]);
  render(<ClassesPage />);
  await act(async () => {});
  const stale = pending<LiveClass[]>();
  listClasses.mockReturnValueOnce(stale.p);
  await act(async () => vi.advanceTimersByTime(30_000));
  setInterest.mockResolvedValue({ interested: 5, mine: true, position: 5 });
  await act(async () => fireEvent.click(screen.getByRole("button", { name: "I'm interested" })));
  await act(async () => stale.ok([cls()]));
  expect(screen.getByRole("button", { name: "Interested" })).toBeInTheDocument();
});

it("fills the stars at once and empties them again if the rating isn't saved", async () => {
  listClasses.mockResolvedValue([cls({ phase: "done", seated: true })]);
  const save = pending<never>();
  rateClass.mockReturnValue(save.p);
  render(<ClassesPage />);
  const four = await screen.findByRole("button", { name: "4 of 5 stars" });
  fireEvent.click(four);
  expect(four).toHaveAttribute("aria-pressed", "true");
  await act(async () => save.fail(new Error("offline")));
  expect(four).toHaveAttribute("aria-pressed", "false");
  expect(screen.getByRole("alert")).toHaveTextContent("Couldn't save your rating");
});
