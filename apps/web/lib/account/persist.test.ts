import { beforeEach, describe, expect, it, vi } from "vitest";
import type { Plan } from "@/lib/demo/data";

// Records every call the persistence layer makes, so we can assert the exact SQL verbs it uses.
const calls: string[] = [];
const sent: unknown[] = [];
vi.mock("@/lib/supabase/client", () => {
  const chain = (table: string) => {
    const q = {
      insert: () => (calls.push(`${table}.insert`), q),
      upsert: (...a: unknown[]) => (calls.push(`${table}.upsert`), sent.push(...a), q),
      update: (row: unknown) => (calls.push(`${table}.update`), sent.push(row), q),
      delete: () => (calls.push(`${table}.delete`), q),
      eq: () => q,
      then: (ok: (v: { error: null }) => void) => ok({ error: null }),
    };
    return q;
  };
  return { createClient: () => ({ from: chain }) };
});

const { recordCardReview, updatePlanSteps } = await import("./persist");

const plan: Plan = { id: "p1", sessionId: "s1", subject: "Java Programming", deadline: "2026-10-17T04:30:00.000Z", mode: "crash", hours: 3, steps: [] };

describe("plans for a signed-in student", () => {
  beforeEach(() => {
    calls.length = 0;
    sent.length = 0;
  });

  // The server creates plans now (B3). The browser may only tick and replan its own plan, with a
  // plain UPDATE: the client holds UPDATE on (plan, updated_at) only, so an upsert would fail.
  it("tick/replan is a plain update, never an upsert or insert", async () => {
    expect(await updatePlanSteps(plan)).toEqual({});
    expect(calls).toEqual(["study_plans.update"]);
  });

  it("ticking a step keeps the topics the student called weak", async () => {
    await updatePlanSteps({ ...plan, weak: ["normalization"] });
    expect(sent[0]).toMatchObject({ plan: { steps: [], weak: ["normalization"] } });
  });
});

describe("flashcard reviews", () => {
  it("saves one row per card, replacing the last answer", async () => {
    calls.length = sent.length = 0;
    expect(await recordCardReview("deck", 3, true)).toEqual({});
    expect(calls).toEqual(["flashcard_reviews.upsert"]);
    expect(sent).toEqual([{ content_id: "deck", card_idx: 3, box: 2 }, { onConflict: "user_id,content_id,card_idx" }]);
  });
});
