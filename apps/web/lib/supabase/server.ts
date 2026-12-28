import "server-only";
import { createServerClient } from "@supabase/ssr";
import { cookies } from "next/headers";
import { sessionCookie } from "./portal";

/** Per-request server client (Server Components, Server Actions, Route Handlers). `teacher` picks the teacher portal's sign-in. */
export async function createClient(teacher = false) {
  const store = await cookies();
  return createServerClient(
    process.env.NEXT_PUBLIC_SUPABASE_URL!,
    process.env.NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY!,
    {
      ...sessionCookie(teacher),
      cookies: {
        getAll: () => store.getAll(),
        setAll(cookiesToSet) {
          try {
            cookiesToSet.forEach(({ name, value, options }) => store.set(name, value, options));
          } catch {
            // Called from a Server Component: proxy.ts refreshes the session instead.
          }
        },
      },
    },
  );
}

/** Verified user id from the JWT, or null. Never authorise on getSession() data. */
export async function getUserId(teacher = false): Promise<string | null> {
  const supabase = await createClient(teacher);
  const { data } = await supabase.auth.getClaims();
  return typeof data?.claims?.sub === "string" ? data.claims.sub : null;
}
