import type { Metadata } from "next";
import { cookies } from "next/headers";
import Link from "next/link";
import { redirect } from "next/navigation";
import { Wordmark } from "@/components/brand/Wordmark";
import { TeachShell } from "@/components/teach/Shell";
import { ThemeToggle } from "@/components/theme/ThemeToggle";
import { UiLangProvider } from "@/lib/i18n/context";
import { isLang, UI_LANG_COOKIE } from "@/lib/i18n/ui";
import { createClient, getUserId } from "@/lib/supabase/server";

export const metadata: Metadata = { title: { default: "Teacher", template: "%s | VibrantLearn" } };

/** The teacher portal: live classes only. Students never see it; teachers never see the study app. */
export default async function TeacherLayout({ children }: LayoutProps<"/teach">) {
  const userId = await getUserId(true);
  if (!userId) redirect("/teach/login?next=/teach");
  // The mirror of app/app/layout.tsx: a student account that isn't a teacher goes back to the sign-in page.
  // Teaching needs its own account, made at /teach/signup. (An account that is already both keeps both.)
  const supabase = await createClient(true);
  const [teacher, student] = await Promise.all([
    supabase.from("teachers").select("user_id").eq("user_id", userId).maybeSingle(),
    supabase.from("profiles").select("onboarded_at").eq("id", userId).maybeSingle(),
  ]);
  if (!teacher.error && !teacher.data && student.data?.onboarded_at) redirect("/teach/login?error=student");
  const saved = (await cookies()).get(UI_LANG_COOKIE)?.value;
  return (
    <UiLangProvider initial={isLang(saved) ? saved : "en"}>
      <div className="min-h-dvh">
        <a href="#main" className="sr-only focus:not-sr-only focus:fixed focus:top-4 focus:left-4 focus:z-[70] focus:rounded-md focus:bg-surface focus:px-3 focus:py-2">
          Skip to content
        </a>
        
        <header className="flex items-center justify-between gap-4 border-b border-line px-4 py-3 sm:px-8">
          <Link href="/teach" className="flex items-center gap-3 no-underline" aria-label="Teacher portal home">
            <Wordmark height={22} href={null} />
            <span className="rounded-full bg-violet/10 px-2.5 py-0.5 text-sm font-medium text-violet">Teacher</span>
          </Link>
          <div className="flex items-center gap-2">
            <ThemeToggle />
            <form action="/auth/signout?from=teach" method="post">
              <button type="submit" className="btn btn-secondary">Sign out</button>
            </form>
          </div>
        </header>
        <TeachShell>{children}</TeachShell>
      </div>
    </UiLangProvider>
  );
}
