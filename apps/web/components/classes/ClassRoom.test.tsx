import { act, cleanup, fireEvent, render, screen } from "@testing-library/react";
import { afterEach, expect, it, vi } from "vitest";
import type { ChatMessage } from "@/lib/api/classes";

const readChat = vi.fn();
const sendChat = vi.fn();
vi.mock("@/lib/api/classes", () => ({
  joinClass: async () => ({ room_url: "https://meet.example/x", room: "x", role: "student", display_name: "me", ends_at: "2026-12-23T12:00:00Z" }),
  jitsiSrc: () => "https://meet.example/x",
  readChat: (...a: unknown[]) => readChat(...a),
  sendChat: (...a: unknown[]) => sendChat(...a),
}));
const { ClassRoom } = await import("./ClassRoom");

const msg = (id: number, body: string, mine = false): ChatMessage => ({ id, author: mine ? "me" : "asha", body, at: "2026-12-23T11:00:00Z", bot: false, mine, hidden: null });
const chat = (messages: ChatMessage[]) => ({ messages, strikes: 0, strikes_to_remove: 3, removed: false });

afterEach(cleanup);

it("still shows a message someone sent just before mine", async () => {
  Element.prototype.scrollIntoView = vi.fn();
  // The server's side: everything after the id the browser says it has.
  const all = [msg(1, "hello")];
  readChat.mockImplementation(async (_: string, after: number) => chat(all.filter((m) => m.id > after)));
  sendChat.mockImplementation(async () => {
    all.push(msg(2, "from asha"), msg(3, "from me", true)); // hers landed first
    return { message: all[2], strikes: 0, strikes_to_remove: 3, removed: false };
  });
  render(<ClassRoom id="c1" backHref="/app/classes" />);
  await screen.findByText("hello");
  fireEvent.change(screen.getByLabelText("Message the class"), { target: { value: "from me" } });
  await act(async () => fireEvent.click(screen.getByRole("button", { name: "Send" })));
  expect(await screen.findByText("from me")).toBeInTheDocument();
  expect(await screen.findByText("from asha")).toBeInTheDocument();
});
