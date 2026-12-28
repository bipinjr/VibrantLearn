import { createBrowserClient } from "@supabase/ssr";
import { isTeachPath, sessionCookie } from "./portal";

const clients: { student?: ReturnType<typeof createBrowserClient>; teacher?: ReturnType<typeof createBrowserClient> } = {};

/** Browser client (publishable key, reads under RLS) for the portal this page belongs to. One of each per tab. */
export function createClient() {
  const teacher = isTeachPath(window.location.pathname);
  return (clients[teacher ? "teacher" : "student"] ??= createBrowserClient(
    process.env.NEXT_PUBLIC_SUPABASE_URL!,
    process.env.NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY!,
    { ...sessionCookie(teacher), isSingleton: false },
  ));
}
