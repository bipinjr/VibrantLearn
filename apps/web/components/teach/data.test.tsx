import { act, cleanup, render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";

const myTeaching = vi.fn();
vi.mock("@/lib/api/classes", () => ({ myTeaching: () => myTeaching(), listClasses: async () => [] }));
const path = vi.fn(() => "/teach");
vi.mock("next/navigation", () => ({ usePathname: () => path() }));
vi.mock("@/components/app/Page", () => ({ PageTransition: ({ children }: { children: React.ReactNode }) => children }));
vi.mock("./parts", () => ({ Application: () => null, Questionnaire: () => null }));
const { TeachShell } = await import("./Shell");

const teaching = (status: string) => ({ teacher: { status }, earnings: null, stats: null, payout: null, documents: [] });
const page = (
  <TeachShell>
    <input aria-label="What you'll teach" />
  </TeachShell>
);

describe("teacher portal", () => {
  afterEach(() => {
    cleanup();
    vi.useRealTimers();
    vi.resetAllMocks();
    path.mockReturnValue("/teach");
  });

  it("keeps a half-filled form when a background refresh fails", async () => {
    vi.useFakeTimers();
    path.mockReturnValue("/teach");
    myTeaching.mockResolvedValueOnce(teaching("verified")).mockRejectedValue(new Error("offline"));
    render(page);
    await act(() => vi.advanceTimersByTimeAsync(0));
    screen.getByRole<HTMLInputElement>("textbox").value = "Normal forms";
    await act(() => vi.advanceTimersByTimeAsync(30_000));
    expect(myTeaching).toHaveBeenCalledTimes(2);
    expect(screen.getByRole("textbox")).toHaveValue("Normal forms");
  });

  it("says so when the first load fails", async () => {
    path.mockReturnValue("/teach");
    myTeaching.mockRejectedValue(new Error("offline"));
    render(page);
    expect(await screen.findByRole("alert")).toHaveTextContent("Couldn't load your dashboard");
  });

  it("lets a suspended teacher reach the appeal page and nothing else", async () => {
    path.mockReturnValue("/teach");
    myTeaching.mockResolvedValue(teaching("suspended"));
    const { unmount } = render(page);
    expect(await screen.findByRole("link", { name: "Write to us" })).toHaveAttribute("href", "/teach/health");
    expect(screen.queryByRole("textbox")).toBeNull();
    unmount();
    path.mockReturnValue("/teach/health");
    render(page);
    expect(await screen.findByRole("textbox")).toBeInTheDocument();
  });
});
