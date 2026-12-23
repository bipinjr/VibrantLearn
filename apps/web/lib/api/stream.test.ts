import { afterEach, describe, expect, it, vi } from "vitest";
import { parseEvents, streamMessage, type StreamEvent } from "./stream";

vi.mock("@/lib/supabase/client", () => ({ createClient: () => ({ auth: { getSession: async () => ({ data: { session: null } }) } }) }));

describe("SSE parsing", () => {
  it("handles an event split across two network chunks", () => {
    const first = parseEvents('event: status\ndata: {"label":"Building your plan"}\n\nevent: block\ndata: {"type":"te');
    expect(first.events).toEqual([{ event: "status", data: { label: "Building your plan" } }]);
    const second = parseEvents(first.rest + 'xt","text":"ನಮಸ್ಕಾರ"}\n\n');
    expect(second.events).toEqual([{ event: "block", data: { type: "text", text: "ನಮಸ್ಕಾರ" } }]);
    expect(second.rest).toBe("");
  });

  it("skips unknown and malformed events instead of showing them", () => {
    const { events } = parseEvents("event: hack\ndata: {}\n\nevent: block\ndata: not json\n\n");
    expect(events).toEqual([]);
  });
});

describe("a reply that never finishes", () => {
  afterEach(() => vi.unstubAllGlobals());
  const status = 'event: status\ndata: {"label":"Building your plan"}\n\n';
  async function run(body: ReadableStream) {
    vi.stubGlobal("fetch", async () => new Response(body));
    const got: StreamEvent[] = [];
    await streamMessage("s1", { text: "hi", id: "m1" }, (e) => got.push(e));
    return got.map((e) => e.event);
  }
  const bytes = (s: string) => new TextEncoder().encode(s);

  it("ends in an error when the connection drops", async () => {
    let sent = false;
    const body = new ReadableStream({
      pull(c) {
        if (sent) return c.error(new TypeError("network error"));
        sent = true;
        c.enqueue(bytes(status));
      },
    });
    expect(await run(body)).toEqual(["status", "error"]);
  });

  it("ends in an error when the server stops early, and not after done", async () => {
    const of = (s: string) => new ReadableStream({ start: (c) => (c.enqueue(bytes(s)), c.close()) });
    expect(await run(of(status))).toEqual(["status", "error"]);
    expect(await run(of(status + 'event: done\ndata: {"messageId":"m2","servedFrom":"ml"}\n\n'))).toEqual(["status", "done"]);
  });
});
