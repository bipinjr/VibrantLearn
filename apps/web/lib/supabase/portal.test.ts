import { expect, it } from "vitest";
import { isTeachPath, sessionCookie } from "./portal";

it("only the teacher portal uses the teacher sign-in", () => {
  for (const p of ["/teach", "/teach/login", "/teach/room/1", "/teach?x=1"]) expect(isTeachPath(p)).toBe(true);
  for (const p of ["/", "/app", "/app/classes/1", "/teachers", "/login", "/app?next=/teach"]) expect(isTeachPath(p)).toBe(false);
  expect(sessionCookie(true).cookieOptions?.name).toBeTruthy();
  expect(sessionCookie(false)).toEqual({}); // existing student sign-ins keep working
});
