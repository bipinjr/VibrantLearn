import { beforeEach, describe, expect, it, vi } from "vitest";

type Res = { data: unknown; error: { message: string } | null };
let results: Record<string, Res>;
vi.mock("server-only", () => ({}));
vi.mock("@/lib/supabase/server", () => ({
  createClient: async () => ({
    from: (table: string) => {
      const q: Record<string, unknown> = { then: (ok: (r: Res) => void) => ok(results[table]) };
      for (const m of ["select", "eq", "order", "limit", "maybeSingle"]) q[m] = () => q;
      return q;
    },
  }),
}));

const { loadAccount, loadThread } = await import("./load");
const down: Res = { data: null, error: { message: "down" } };

describe("loading a signed-in student", () => {
  beforeEach(() => {
    const none: Res = { data: [], error: null };
    results = { profiles: { data: { username: "asha" }, error: null }, study_sessions: none, messages: none, study_plans: none, files: none };
  });

  it("no profile yet means setup, but a failed read does not", async () => {
    results.profiles = { data: null, error: null };
    expect(await loadAccount("u")).toBeNull();
    results.profiles = down;
    await expect(loadAccount("u")).rejects.toThrow("down");
  });

  it.each(["study_sessions", "study_plans", "files"])("a failed %s read never shows an empty app", async (table) => {
    results[table] = down;
    await expect(loadAccount("u")).rejects.toThrow("down");
  });

  it("a failed chat read never shows an empty chat", async () => {
    results.messages = down;
    await expect(loadThread("s")).rejects.toThrow("down");
  });

  it("keeps the weak topics with the plan", async () => {
    results.study_plans = { data: [{ id: "p", plan: { steps: [], weak: ["joins"] } }], error: null };
    expect((await loadAccount("u"))?.plans[0].weak).toEqual(["joins"]);
  });
});
