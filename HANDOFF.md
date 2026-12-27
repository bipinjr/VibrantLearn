# VibrantLearn: Handoff

| | |
|---|---|
| **Product** | VibrantLearn, *Web: AI-Powered Personalized Learning Path Generator (Smart EdTech Learning System)* |
| **Owners** | Bipin A (lead; backend, AI, database), Darshan H.S. (frontend, UX, quality) |
| **Project guide** | Prof. Preetha Sarathy |
| **Phase** | v0.5: student app, live classes, moderation bot, teacher portal |
| **Status date** | 27 December 2026 |
| **Live** | [Website](https://vibrantlearn.vercel.app) · [API health](https://vibrantlearn-api.vercel.app/api/v1/health) |
| **Local demo** | `START-DEMO.bat`, then **Try the demo** at http://localhost:3000 |
| **Demo accounts** | Separate shared accounts with sample data, one-click buttons on both sign-in pages. How to rebuild them: [RUNBOOK](docs/ops/RUNBOOK.md) |
| **Full spec** | [PRD](docs/handbook/PRD.md) · [Teacher spec](docs/handbook/TEACHER.md) · [Task list](BUILD_PLAN.md) |

Status key: ✅ built and covered by checks · 🟡 works, with a limit named here · ⬜ not built or not measured

## 1. What it does

Indian college students cram for internals and semester exams with no plan, often in a language that isn't their strongest. VibrantLearn turns one sentence ("Java internal tomorrow 10am") or their own notes into a timed study path with notes, likely questions, quizzes and flashcards, in English, Kannada or Hindi. It also connects them with college teachers for small evening live classes.

## 2. Features

| # | Feature | Status | Notes |
|---|---|---|---|
| F1 | Landing page | ✅ | Plan demo, live-class section, light and dark themes |
| F2 | Sign-in and onboarding | 🟡 | Email sign-in, forgot password, change password. Google sign-in is built but hidden until it is set up in Supabase |
| F3 | Student dashboard | ✅ | Next step, countdown, active plans, recent sessions |
| F4 | Study chat | ✅ | Replies stream from the API and are saved together with the plan |
| F5 | Understanding requests | ✅ | English, Kannada, Hindi, Kanglish, Hinglish. Intent model: 765 training lines, 0.75 accuracy on held-out phrasings ([report](docs/ml-report.md)) |
| F6 | Study plans | ✅ | Sprint, crash, steady and deep plans; weak topics first; tick and replan |
| F7 | Uploads | 🟡 | Signed uploads, file content checked, text extracted and split. Photos and scanned pages are refused with advice: reading text from pictures (OCR) is not built |
| F8 | Ask your notes | ✅ | Answers from the student's own files, with the page they came from |
| F9 | Notes, questions, quizzes, flashcards | ✅ | Written by Groq, cached; quizzes are graded on the server |
| F10 | Settings and data control | ✅ | Preferences, usage, export, account deletion with file clean-up |
| F11 | Rate limits and audit log | ✅ | Kept in PostgreSQL, per user |
| T1–T10 | Teacher portal | 🟡 | Onboarding, demand board, rooms, attendance, earnings, profile, health and appeals. Payouts are recorded only: no payment provider is connected, so no money moves |
| | Live classes | ✅ | Interest queue, seat rules, automatic cancellation, moderated chat. Video runs on a public Jitsi server |
| | Rewards | ✅ | Points, streaks, badges, opt-in leaderboard |

## 3. Checks

| Check | Last result |
|---|---|
| Web tests (Vitest) | 175 passed, 1 skipped, 28 Dec |
| API tests (pytest) | 280 passed, 10 skipped (these need a test database), 28 Dec |
| Browser walkthrough of the local demo | 17 of 17 steps, with AI on and with no AI key, 27 Dec |
| Lint and strict types, web and API | Clean, 27 Dec |
| Production build | Passes on Next.js 16.4.6, 27 Dec |
| Known vulnerabilities, web production packages | None (`pnpm audit --prod`), 27 Dec |
| Live website, signed out | Home, sign-in and API health respond, 27 Dec |
| Live website, signed in | Not covered by this check |
| Database security tests (pgTAP) | 64 checks; last recorded pass October, not re-run on 27 Dec |
| Lighthouse, load test | ⬜ never measured |

## 4. Known limits

- **Demo rules are on in production:** teachers are approved at once, and a class can run with one student. Before real users join, set `TEACHER_AUTO_VERIFY=false`, `CLASS_MIN_STUDENTS=10` and `CLASS_MIN_LEAD_MIN=30`.
- **Free hosting:** Supabase pauses an unused project, and then nobody can sign in. Open the live site before a demo.
- **Syllabus data** has not been checked against the official BCU SEP document.
- **Kannada and Hindi text** still needs a native speaker's review.
- **Supabase sign-in cookies** can be read by scripts on the page; the strict content security policy is the protection.

## 5. What's left, in order

| Priority | Task |
|---|---|
| P1 | Set up Google sign-in, and match the 12-character password rule in Supabase |
| P1 | Get the Kannada, Hindi and syllabus content reviewed |
| P1 | Rotate the API keys that were shared in chat during development |
| P2 | Measure Lighthouse and load; record the numbers in `MEMORY.md` |
| P2 | Security review by someone who did not write the code |
| P2 | Read text from photos and scanned notes |
| Later | Payment provider, notifications, our own video server |

## 6. Verify it yourself

1. Run `START-DEMO.bat` and wait for the browser.
2. In another terminal: `uv run --no-project --with playwright python apps/web/e2e/smoke.py`. Expect **"All 17 steps passed."** If `GROQ_API_KEY` is set, set `EXPECT_AI=1` first.
3. All other commands are in the [README](README.md#-run-it).

Decisions and history: [MEMORY.md](MEMORY.md) · [CHANGELOG.md](CHANGELOG.md)
