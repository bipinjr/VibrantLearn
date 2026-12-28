import type { Metadata } from "next";
import { demoAccount } from "@/lib/demo/accounts";
import { emailAuthEnabled } from "@/lib/demo/mode";
import { AuthForm } from "@/app/(auth)/AuthForm";

export const metadata: Metadata = { title: "Teacher sign in" };

export default async function TeacherLoginPage({ searchParams }: PageProps<"/teach/login">) {
  const sp = await searchParams;
  const next = typeof sp.next === "string" && sp.next.startsWith("/teach") ? sp.next : "/teach";
  const notice =
    sp.error === "link"
      ? "That confirmation link has expired or was opened in a different browser. Sign in here, or create the account again for a new link."
      : sp.error === "google"
        ? "Google sign-in didn't finish. Try again, or use your email."
        : sp.error === "student"
        ? "You signed in with a student account. Choose \"I'm a student\" above, or sign in as a teacher here."
        : sp.error === "demo"
        ? "The demo teacher account isn't available right now. Try again in a minute, or use your own account."
        : undefined;
  return <AuthForm mode="signin" teacher next={next} notice={notice} googleEnabled={process.env.GOOGLE_AUTH_ENABLED === "true"} demo={false} demoAccount={demoAccount("teacher") !== null} emailEnabled={emailAuthEnabled()} />;
}
