import "@testing-library/jest-dom/vitest";
import { cleanup } from "@testing-library/react";
import { afterEach, vi } from "vitest";

// Testing Library only unmounts by itself when vitest globals are on (they aren't here). Without this,
// React work scheduled by a test that already finished can run after jsdom is torn down and fail
// the run with "window is not defined" (seen on main CI, Dec 21 2026).
afterEach(() => cleanup());

// Server-only modules are imported by server actions under test; the guard only matters in Next.
vi.mock("server-only", () => ({}));
