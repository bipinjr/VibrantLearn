# MEMORY.md — VibrantLearn project memory

Living record for humans and AI agents. Read at the start of every session; update at the end. Newest entries at the top of each section. Keep it factual and short.

---

## Current status

- **Phase:** Student side prototype v0.4 (target ~40% of full product)
- **Milestone:** Supabase connected (project `vibrantlearn-dev`, Tokyo region), migrations + seed applied, 36/36 RLS tests pass; real accounts read/write Supabase; AI notes + open questions live via Groq; app UI in en/kn/hi
- **Last updated:** 2026-10-09 by Bipin A + Claude. See HANDOFF.md for the PRD-format status.

### Milestone tracker

| # | Milestone | Status |
|---|---|---|
| M0 | Repo, tooling, CI, env, Vercel + Supabase linked | ◐ Supabase linked; Vercel not yet |
| M1 | Schema, RLS, storage policies, seed, pgTAP | ✅ applied on cloud; 36/36 pgTAP pass; advisors clean |
| M2 | Design system, landing, auth, onboarding | ◐ email sign-in wired; real sign-up not yet tested end to end; Lighthouse not run |
| M3 | Dashboard shell, sessions, streaming chat | ◐ real accounts load/save via Supabase; SSE pending |
| M4 | ML intake (intent, entities, urgency) | ☐ |
| M5 | Scheduler, plan view, checkpoints, replan | ☐ |
| M6 | Uploads, validation, extraction, FTS, file mentions | ☐ |
| M7 | Groq, prompts, cache, notes/questions/quiz/flashcards | ☐ |
| M8 | Rate limits, usage meter, export, delete, audit | ☐ |
| M9 | Security review, a11y pass, load test, demo seed | ☐ |

---

## Product facts (do not change without the team)

- Name **VibrantLearn**; official title *Web - AI-Powered Personalized Learning Path Generator [Smart EdTech Learning System]*.
- College project at KLE Society's S. Nijalingappa College (BCA), Academic Year 2026-27; planned to become a startup.
- Owners: **Bipin A** (lead) and **Darshan H.S.** The product belongs to them.
- Username rule: 3–30 chars, letters, digits, `.` and `|` only.
- Languages for generated content: English, Kannada, Hindi.
- Full product (later): teacher marketplace, live classes of 10–40 students (₹2,000 per class), moderation bot (3 warnings → suspension), notifications, referrals, analytics.

---

## Decisions (ADR-lite)

| Date | Decision | Why |
|---|---|---|
| 2026-10-16 | Live classes (v0.5) built next, before G3-G7 (Lighthouse, load test, deploy, security review, final docs) | Owner asked for live classes urgently; G3-G7 resume right after |
| 2026-10-16 | **Scope change (Bipin):** build every roadmap version (v0.5 teachers + live classes, v0.6, v1.0), in order: finish v0.4 first | Owner wants the full product now; v0.4 first keeps the college submission safe and gives teachers students to teach |
| 2026-10-17 | Video on meet.ffmuc.net (VIDEO_BASE_URL) for the prototype | meet.jit.si makes the host sign in with Google/GitHub since Aug 2023; owner chose no login. Self-host Jitsi for production |
| 2026-10-17 | Rewards: effort points (daily caps), streaks, badges, opt-in weekly leaderboard by username | Owner choice; never ranks marks or shows weak topics |
| 2026-10-17 | Teacher payouts paid on the 1st of each month | Owner choice; the dashboard shows the real date |
| 2026-10-17 | Teacher credentials: degree required; staff ID, UGC-NET/KSET, B.Ed/D.El.Ed, CTET/TET optional; AISHE/UDISE+ code optional | Owner's list adapted: B.Ed/TET/UDISE+ are school credentials, most of our teachers teach college |
| 2026-12-27 | Shared demo accounts are `demo.student@example.com` and `demo.teacher@example.com`, never a real person's account | The demo buttons let any visitor in; the owners' own accounts stay private, normal logins |
| 2026-10-17 | Separate teacher dashboard now (/teach, own sign-in and nav), single account later: identity in public.teachers keyed by auth user, status service-role only, no teacher column on profiles, and teachers are no longer forced out of /app. To merge later: one sign-in page with a role switcher, shared shell | TEACHER.md "Scope for now" |
| 2026-10-17 | Reviewers = internal.reviewers (SQL only); abipin10373@gmail.com added. Promise: "Under review, usually within 2 days" | TEACHER.md T1 + question 5 default |
| 2026-10-17 | CLASS_MIN_STUDENTS / CLASS_MIN_LEAD_MIN settings (default 10 / 30) can only lower the rules, for local demos | Owner demos with two accounts; production keeps 10 students, 30 min lead |
| 2026-10-17 | Account type = has a public.teachers row (written only by the API). Teachers are redirected from /app and /onboarding to /teacher | Owner wants separate teacher and student logins; role never lives in user-editable metadata |
| 2026-10-17 | `TEACHER_AUTO_VERIFY` (default false) skips manual teacher review, for the localhost demo only | Owner demos locally; production keeps manual verification |
| 2026-10-17 | Withdraw = request; status to_be_paid -> requested -> paid (team pays by bank transfer) | Still no payment provider (2026-10-16 decision) |
| 2026-10-16 | Jitsi opens in a new tab, not an iframe. Upgrade path: self-hosted Jitsi or JaaS with JWT, then embed again and kick removed users from the video | meet.jit.si ends embedded calls after 5 minutes; JaaS free tier is 25 users, below a 41-person class |
| 2026-10-16 | Class chat moderated by our bot; Jitsi's own chat hidden. Fail open if the LLM is down | Owner wants a bot catching ill messages; a Groq outage must not silence a class |
| 2026-10-16 | Live video: Jitsi embed (meet.jit.si for the prototype; self-host or 8x8 JaaS later) | Free, open source, no account needed to start |
| 2026-10-16 | Payments: none in the prototype. Classes are free; teacher earnings tracked as "to be paid" | Owner's call; avoids a payment provider and KYC for now. Add Razorpay later |
| 2026-10-16 | Class rules: platform fee 20% shown before posting; under 10 students at start -> auto-cancel; teacher no-show -> refund + warning; mobile = installable PWA with offline plans | Owner accepted the proposed defaults for the roadmap's open questions |
| 2026-10-16 | DOCX/PPTX read with zipfile + defusedxml, not python-docx/python-pptx (removed) | Those parse with lxml, which defusedxml does not protect from XXE; also dropped Pillow/XlsxWriter |
| 2026-10-16 | Text/code uploads stored as `text/plain`, chosen by the server from the extension | Browsers report unreliable types (.ts as video/mp2t); files are always downloaded, never rendered |
| 2026-10-16 | **Server owns messages and plans.** Signed-in chat goes through `POST /api/v1/sessions/{id}/messages` (SSE); clients lost INSERT on `messages` and INSERT/DELETE on `study_plans`. Supersedes the 2026-10-08 interim client-writes decision for those two tables | BUILD_PLAN B3: a tampered client must not invent replies, `served_from` numbers or plans |
| 2026-10-16 | Phase E (Python intake) done before B2/B3 | The streaming endpoint needs the Python parser/scheduler; building it in TS first would be throwaway |
| 2026-10-16 | Intent: classifier first, rules only below confidence 0.15 | Holdout: classifier 0.75, rules 0.36; higher thresholds let the weaker rules override |
| 2026-10-16 | AI calls moved into FastAPI (`app/llm/`): shared `internal.llm_cache`, `internal.usage_events` per call; the Next `/api/notes` route stays only for the demo | D1 groundwork; one cache across instances and students |
| 2026-10-15 | **Security fixes applied after an external code review**: `safeNext` rejects control characters and re-checks the resolved path; the client INSERT policy on `storage.objects` is dropped (uploads go through server-issued signed URLs only); the username rate limit is keyed by user id instead of a spoofable `x-forwarded-for` | Three real holes found by review; see Security review log |
| 2026-10-15 | **Crash-plan scheduler fills the exam-day morning with real syllabus topics** and only offers "Redo the questions you got wrong" after a quiz actually happened; 20 minutes are reserved so the closing mock test always fits | A student opening the app at 10:40 PM got a plan with zero topics |
| 2026-10-15 | `BUILD_PLAN.md` (ordered task list for Claude Code) and `docs/setup/MANUAL_STEPS.md` (human-only steps) are the two documents that drive the rest of v0.4 | One place to resume from |
| 2026-10-09 | **Signed-in students write their own messages, plans and profile directly to Supabase** (column grants + RLS owner checks), not through the Python API, until the API is hosted. AI content and files stay server-only | Python API isn't hosted yet; every write still limited to the student's own rows |
| 2026-10-09 | AI routes live in Next for now: `/api/notes` (syllabus topic → notes en/kn/hi) and `/api/demo/chat` (open questions), allowed for signed-in users (verified JWT) or the local demo; shared helper `lib/server/groq.ts` (timeout, one 429 retry, status-only error logs) | Python API not hosted; same server-only key rule |
| 2026-10-09 | Notes are written in 3 Groq calls: write English → strict examiner review/correct → translate that exact text to kn/hi keeping technical terms in English. Cached per process per topic (`notes-v4`) | One-shot 3-language output had a factual error (lossy 2NF example) and translated terms (ಪ್ರಾಥಮಿಕ ಕೀ) |
| 2026-10-09 | Groq models: `openai/gpt-oss-20b` (chat), `openai/gpt-oss-120b` (notes); override with GROQ_MODEL / GROQ_NOTES_MODEL. Python config updated to match | This project's key returns `model_not_found` for the Llama IDs |
| 2026-10-09 | Parser reads Kannada/Devanagari script + digits and Kanglish/Hinglish (`toLatin`, `detectRomanLang` in `lib/demo/parse.ts`); replies use the language the student typed in | Owner: Kannada typed in English letters must be recognised |
| 2026-10-09 | App interface in en/kn/hi: `t("English text")` from `lib/i18n/ui.ts` (missing key = English), switch in Settings → Appearance, cookie `vl_ui_lang` so the server renders it on first paint. Separate from the notes language | Some students want English menus with Kannada notes; no DB change |
| 2026-10-08 | Demo-only Next route `/api/demo/chat` calls Groq server-side for open questions (cookie + DEMO_MODE gated, in-memory limit, 20 s timeout) | Owner wants any question answered in the demo; production path stays FastAPI app/llm |
| 2026-10-08 | Specs moved to docs/handbook/, setup to docs/setup/, PDF source to docs/features-guide/; HANDOFF.md tracks PRD status | Owner asked for a clearly organised folder |
| 2026-10-08 | Code lives in `E:StartupVibrantLearnCode` (monorepo root); original docs folder left untouched | Bipin A's choice |
| 2026-10-08 | Cloud Supabase project for dev instead of local Docker | Local C: drive full, Docker couldn't pull images |
| 2026-10-08 | **Demo mode**: "Try the demo" opens the full app on sample data with a local parser + scheduler (no Supabase, no LLM). Server-only `DEMO_MODE=true`, httpOnly cookie, always off on Vercel production | Bipin A wants a working, dynamic demo now; real login later |
| 2026-10-08 | **Motion direction changed** by Bipin A: richer, app-like motion (scroll-driven landing, page transitions, staggered entrances, tick bursts, flip/swipe cards). Still compositor-only with reduced-motion fallbacks. Overrides FRONTEND.md "one orchestrated moment" | Owner wants it to look superb and professional |
| 2026-10-08 | Nonce CSP in `proxy.ts` for every page; `cacheComponents`/PPR turned off | Nonces need per-request rendering (Next docs: PPR incompatible with nonce CSP) |
| 2026-10-08 | Consent checkbox lives on onboarding step 1 (recorded as `profiles.consent_at`), privacy notice linked at sign-up | One honest consent record before any profile data is stored |
| 2026-10-08 | Client writes limited by column grants: profiles (prefs only), study_sessions (insert/update, no delete), plan_checkpoints (done_at only). Session delete, quiz attempts and username go through the API | Storage cleanup on delete; server-scored quizzes; reserved-word check lives in API |
| 2026-10-08 | Tailwind turbopack loader scoped to `globals.css` only; semantic colours in `@theme inline` | Loader on `*.css` broke CSS modules; `inline` lets `data-theme="dark"` panels re-theme |
| 2026-10-08 | Next.js 16 for web, FastAPI for API, both on Vercel from one GitHub monorepo | Team preference; one host; same-origin via rewrites |
| 2026-10-08 | Supabase for Postgres + Auth + Storage (described as PostgreSQL in documents) | Free tier, RLS, auth built in |
| 2026-10-08 | Upload limit 50 MB on free plan (config `MAX_UPLOAD_MB`), 100 MB after moving to Supabase Pro | Supabase free plan caps file size at 50 MB |
| 2026-10-08 | Uploads go browser → Storage via signed URL | Vercel functions reject request bodies over 4.5 MB |
| 2026-10-08 | Image OCR in the browser with Tesseract.js | Groq had no production vision model when checked |
| 2026-10-08 | Retrieval with Postgres full-text search + TF-IDF re-rank, no embeddings in v0.4 | Free, no extra API, explainable; pgvector is a future upgrade |
| 2026-10-08 | Local ML + deterministic scheduler before any LLM call; aggressive caching | Groq free tier ≈ 30 requests/min per model; token cost |
| 2026-10-08 | Rate limits stored in Postgres | Serverless instances share no memory |
| 2026-10-08 | Logo: wordmark "vibrantlearn." (Bricolage Grotesque 800, Ember full stop), app icon "v." on Ink | Chosen by Bipin (direction 4 of 4 on the logo canvas); earlier gradient V logo rejected as corny |
| 2026-10-08 | UI palette: Ink + Mist base, Ember single accent (Ink text on Ember buttons), gradient only on the plan route line | Matches the wordmark; white on Ember fails contrast |
| 2026-10-08 | Motion: CSS first, React `<ViewTransition>` for routes, Motion library only for gestures; strict anti-slop rules in FRONTEND.md | Bipin wants smooth animations without AI-template look |
| 2026-10-08 | PYQ feature generates questions *in the style of* past papers; no scraping of copyrighted papers | Legal safety |

---

## Platform facts checked (re-verify before relying on them)

| Date checked | Fact | Source |
|---|---|---|
| 2026-10-08 | Supabase 2026-04 change: new public tables are NOT exposed to the Data API by default; grant explicitly | supabase.com/changelog |
| 2026-10-08 | Next 16.4: `setAll(cookies, headers)` in @supabase/ssr 0.12 must also forward cache headers; ViewTransition works in App Router with no config; `Link`/`router.push` take `transitionTypes` | node_modules/next/dist/docs, @supabase/ssr types |
| 2026-10-08 | Supabase CLI 2.120: `db advisors --local/--linked --fail-on`, `test db --linked`, `config push` exist | `npx supabase <cmd> --help` |
| 2026-10-08 | Supabase free plan global file size limit: 50 MB; Pro up to 500 GB | supabase.com/docs/guides/storage/uploads/file-limits |
| 2026-10-08 | Vercel Functions: 4.5 MB request/response body; Hobby max duration 300 s; Python bundle 500 MB; Hobby memory 2 GB | vercel.com/docs/functions/limitations |
| 2026-10-08 | Next.js latest stable 16.4; `middleware.ts` renamed to `proxy.ts` in v16 | nextjs.org/blog, nextjs.org/docs/messages/middleware-to-proxy |
| 2026-10-08 | Groq production models include `llama-3.1-8b-instant`, `llama-3.3-70b-versatile`, `openai/gpt-oss-120b`, `openai/gpt-oss-20b`; prompt-guard models in preview; no production vision model listed | console.groq.com/docs/models |
| 2026-10-08 | Groq free tier for `llama-3.1-8b-instant` reported at ~30 RPM, 14,400 RPD, 6,000 TPM | Third-party summary; confirm in Groq console |
| 2026-10-08 | Supabase `getClaims()` verifies JWTs locally with asymmetric signing keys; JWKS at `/auth/v1/.well-known/jwks.json` | supabase.com/docs/guides/auth/jwts |

---

## Known limits and honest notes

- Free tiers cannot actually serve 10,000 concurrent AI users (Groq RPM, Supabase connections). The architecture is stateless and cache-first so it *can* scale with paid tiers; document load-test numbers honestly.
- Syllabus seed covers a few BCU SEP BCA subjects first; other subjects fall back to LLM-generated topic lists marked "unverified".
- OCR quality on handwritten notes will be weak.

---

## Open questions

- [ ] Darshan H.S.'s role
- [ ] Real sign-up end to end with Bipin's email (`npm run demo:rebuild`). Supabase's built-in email only reaches org members: turn off "Confirm email" or add SMTP before others sign up
- [ ] Native-speaker check of the Kannada/Hindi UI text (`apps/web/lib/i18n/ui.ts`) and AI notes
- [ ] **Rotate the Groq key** (it was posted in chat) — steps in `docs/setup/MANUAL_STEPS.md` §1
- [ ] Free disk space on C: so local Supabase (Docker) works
- [ ] Forgot-password flow (not built yet)
- [ ] Verify syllabus seed against the official BCU SEP PDF (marked unverified)
- [ ] `@supabase/ssr` auth cookies are readable by JS by design; SECURITY.md T7 says HttpOnly. Decide: accept, or move all API calls server-side
- [ ] Production domain name
- [ ] Faculty guide name for documents
- [ ] Security contact email for `SECURITY.md` §17

## Handoffs

- **2026-10-16 → next session:** handoff notes were in NEXT_SESSION.md (removed 2026-10-25). E1/E2/E5 on disk, uncommitted (lint + hybrid threshold to tune). Blocked on Bipin: `apps/api/.env` secret key + DB password.

_None yet._

## Security review log

### 2026-12-21 — checklist from a "secure your vibe-coded website" reel (Bipin asked to apply it)

| # | Point | Status |
|---|---|---|
| 1 | Fake payment confirmations (verify webhook signatures) | Not applicable yet: no payment provider. Payout status lives in `internal`, service role only. Verify signatures when one is added |
| 2 | Prompt injection: a student's text can steer the AI | Fixed: moderator message wrapped in `<message>` with an ignore-instructions rule (`moderate-v2`); `</document>` defused in any case or spacing; 9 tests |
| 3 | Preview links reaching production data | Guarded: API refuses to start on a preview holding database secrets unless `PREVIEW_DATABASE_IS_TEST=true`; previews `noindex`. Preview Vercel Authentication still off (owner's call) |
| 4 | Open tables / reading other users' rows by id | Checked: RLS on every table in the migrations; id routes check ownership (`_own`, `_member`, `_reviewer`) |

Noted, not changed: production runs `ENV=development`, `TEACHER_AUTO_VERIFY=true` and `CLASS_MIN_STUDENTS=1` (demo rules kept on purpose, 2026-10-25).

### 2026-10-15 — external review of the whole repo (read-only), fixes applied the same day

| # | Finding | Severity | Status |
|---|---|---|---|
| 1 | `safeNext` allowed `/<tab>/evil.com`: browsers strip control characters before resolving, so it became `//evil.com` and redirected off-site after sign-in | High | Fixed, 16 tests |
| 2 | Crash plans scheduled no syllabus topics when the student started late at night; the exam-day morning only ever held fixed revision items | High (product) | Fixed, 2 regression tests |
| 3 | `own_folder_insert` on `storage.objects` let a signed-in client upload any file straight to the bucket, bypassing extension/size/magic-byte checks and the `files` row | Medium | Fixed, migration `20261015183919_lock_storage_uploads.sql` + pgTAP test 37 |
| 4 | Username rate limit keyed on the first `x-forwarded-for` entry, which the client controls; behind the Next rewrite it could also collapse to one shared bucket | Medium | Keyed by user id; proxy handling tracked as BUILD_PLAN A1 |
| 5 | `savePlan` uses `.upsert()` while the client holds only `update (plan, updated_at)` grants — would fail `42501` on an existing plan id | Low (latent) | Tracked as BUILD_PLAN A2 |
| 6 | Session delete removes the row but not storage objects; will orphan files once uploads are real | Low (latent) | Tracked as BUILD_PLAN A3 |
| 7 | Scheduler tests all started at 8:30 PM IST and never asserted that a plan contains a real topic, which is why #2 survived | Process | `expectRealTopics()` helper added |

Not re-checked (unchanged since the 8 Oct review): CSP and security headers, JWT verification, error shape, no secrets in the client bundle.

## Incidents

_None._

## Session log

- **2026-12-27 (Bipin + Claude):** Demo buttons fixed. They pointed at the owners' own accounts with an outdated password. Now two dedicated accounts plus 12 sample classmates (no passwords), rebuilt with `cd apps/api && uv run python -m data.seed_demo` (`--remove` deletes them). `DEMO_*` updated in `apps/web/.env.local`, `apps/api/.env` and on Vercel. The sample classmates count in the live demand board and leaderboard until removed. Plans: exams up to 7 days away now get daily evening blocks (4-7 day exams used to get one 7-12 hour block); week-long milestones show only their start time. Topic matching ignores the subject's own name, so "X in python" finds X. A student account opening `/teach` now goes back to `/app`; teachers were already kept out of the study app, and accounts that are both still open both. All 40 signed-in checks passed locally and live the same night.

- **2026-12-27 (Bipin + Claude):** Exam prep. Pulled #22-#25 (Next 16.4.6 clears the security advisory; `pnpm audit --prod` is clean). README refreshed: current test counts, right live-class screenshot, run steps for Antigravity/VS Code. Tests no longer depend on a local `DEMO_EMAILS` (`production_rules` fixture). Clean working copy cloned to `E:\VibrantLearn`.

- **2026-10-26 (later):** Password rule is now 12+ chars with lowercase, capital, number and symbol (actions.ts, hints, SECURITY.md); mirror it in Supabase Auth > Password policy. Google sign-in wired for student and teacher pages (teacher failures return to /teach/login) but the Google provider is OFF in Supabase (checked /auth/v1/settings); set it up, then `GOOGLE_AUTH_ENABLED=true` on Vercel. Every section now uses view-transition page changes (`RouteTransition` in marketing, review, teacher portal; PageTransition on onboarding, class room, teacher profile); `.page-in` removed; smooth scroll for in-page links via `data-scroll-behavior`. Demo account sign-in returns `invalid_credentials`: the stored password isn't the accounts' current one. Smoke test: "Next up" regex (Next dev overlay's "next upgrade" notice also matched).

- **2026-12-23 (Bipin):** Bug pass, no design or feature changes (list in CHANGELOG, Unreleased > Fixed). Each fix has a regression test except the camera ones and the marketing links. `settle_overdue()` runs with `/teachers/me` and `/teachers/withdraw`, because `listing()` only reaches back 3 hours. The portal reloads once when the browser still holds another page's `camera=()` policy; the strict header stays. E2E_DB tests pass again (the fake judge didn't know about the `<message>` wrapper from #22). Live sign-in is down because the Supabase project was paused for inactivity (Supabase mail, Dec 1): restore it from the dashboard before about 1 March 2027. Open: not checked in a real browser past sign-in; previews lack the Supabase publishable key, so they return 500.

- **2026-10-26 (Bipin + Claude):** One-click shared demo accounts: "Sign in as the demo student/teacher" buttons on /login and /teach/login (server action `signInDemoAccount`; credentials only in server env `DEMO_STUDENT_*`/`DEMO_TEACHER_*`, set locally and on Vercel, never in the repo or page). Shared accounts can't change password (`setNewPassword` guard) or be deleted (API `DEMO_EMAILS` guard + test). Known gap: a signed-in visitor could still call Supabase `updateUser` directly; turn on Supabase "Secure password change" to close it. Found the Supabase project offline (DNS for adkmznnpspmstizzccgr.supabase.co gone even on 8.8.8.8): likely paused for inactivity; restore it in the dashboard, then re-test the buttons.

- **2026-10-25 (Bipin + Claude):** Deployed. Vercel projects `vibrantlearn` (apps/web) -> https://vibrantlearn.vercel.app and `vibrantlearn-api` (apps/api, framework fastapi) -> https://vibrantlearn-api.vercel.app, both region `hnd1` (next to Supabase Tokyo), git-linked to `main`. Secrets added with the Vercel CLI straight from the `.env` files (never pasted). Vercel Authentication turned off on both so the site and the web->API rewrite are public. `DEMO_MODE=false` on Vercel (demo is also blocked in code when `VERCEL_ENV=production`); demo-friendly class rules kept (`TEACHER_AUTO_VERIFY`, `CLASS_MIN_STUDENTS=1`, `CLASS_MIN_LEAD_MIN=0`). Live-site walkthrough: 26 checks (pages, sign-in guards, headers, API direct + via rewrite, 401s, 360 px). Motion: student/teacher switch is a view transition (pill morphs, form + dial crossfade), theme toggle reveals from the button, every `[role=alert]` pops in. Fixed 20 px overflow of the demo header button at 360 px. Removed NEXT_SESSION.md, NEXT_STEPS.pdf and the unused WaitlistForm; smoke step updated. README rewritten with an animated hero (docs/readme/hero.svg) and fresh screenshots. Open: add https://vibrantlearn.vercel.app to Supabase Auth redirect URLs; signed-in walkthrough on the live site needs a human to sign in; `next build` flagged a Next.js security advisory (upgrade not done yet).

| Date | Who | What changed |
|---|---|---|
| 2026-10-16 | Bipin A + Claude | G2: plural blocks; plan time counts checkpoints; countdown h/min every 30 s; Sparkles removed; dev metrics demo/dev only ('Written by AI' always shown); stat cards -> one progress line; E2E 17/17 |
| 2026-10-16 | Bipin A + Claude | G1: tab bar hidden inside a session; thread padded by the composer's measured height; last control clears the composer at 360 px (510 < 642) and 1280 px (495 < 714) |
| 2026-10-16 | Bipin A + Claude | F5: forgot password: /forgot-password (same answer for any email, Supabase rate limits, 429 message) -> email link -> /auth/callback -> /reset-password (sign-up password rules, needs the link's session); 3 tests |
| 2026-10-16 | Bipin A + Claude | F4: audit_log: upload rejected, rate limit hit, session deleted, export, account deleted; sign-in/failed auth via Supabase auth.audit_log_entries (documented) |
| 2026-10-16 | Bipin A + Claude | F3: DELETE /api/v1/me: typed username, files deleted + verified, auth user deleted (cascade = 0 rows in 11 tables, SQL test on live DB), audited; GET /me/export; Settings wired; 5 tests |
| 2026-10-16 | Bipin A + Claude | F2: GET /api/v1/me returns real allowances from internal.rate_limits + today's files; Settings shows them (incl. AI answers/hour) for signed-in students |
| 2026-10-16 | Bipin A + Claude | F1: limits keyed by user id in internal.rate_limits: messages 30/10min, plans 10/h, AI content 40/h (in-stream: syllabus fallback + reset time, never raises), uploads 20/day + 300 MB/day; 429 + Retry-After + 'try again at 9:40 PM'; every refusal audited |
| 2026-10-16 | Bipin A + Claude | D3: quiz key in internal.quiz_keys (RLS 38/38); POST /quiz/{id}/answers grades server-side, first answer counts; Quiz UI server mode; 9 tests |
| 2026-10-16 | Bipin A + Claude | D2: AI questions/PYQ-style/quiz/flashcards: write -> examiner -> translate, pydantic-validated, one retry, cached, syllabus fallback; tests |
| 2026-10-16 | Bipin A + Claude | D1: AI calls in FastAPI share internal.llm_cache (prompt version|model|kind|source hash) and log every call to internal.usage_events; same topic twice = one Groq call (test); dashboard % from real served_from rows; Next AI routes now demo-only |
| 2026-10-16 | Bipin A + Claude | C4: answers from own notes: @mention/fuzzy file match, FTS scoped to user+session, TF-IDF top 5, <document> delimiters + ignore-instructions rule, source chips, honest not-found with no AI call, cached; 7 tests incl. cross-user + injection |
| 2026-10-16 | Bipin A + Claude | C2: POST /api/v1/files/{id}/process: real size, magic bytes, SHA-256, dedupe, zip-bomb guard, defusedxml, PDF caps; rejects delete object + audit; extraction + chunking (C3 server half) done; 15 hostile-fixture tests |
| 2026-10-16 | Bipin A + Claude | C1: POST /api/v1/sessions/{id}/files/upload-url: allowlist, 120-char/no-path names, safe slug, 50 MB cap (413), 20 files/300 MB per IST day (429), server-chosen content type, audit on rejection; 14 tests |
| 2026-10-16 | Bipin A + Claude | B1: session page loads its thread on the server (newest 500, in order) so a refresh paints it at once; layout no longer loads every message (old oldest-first limit(2000) silently dropped a heavy user's newest messages); files loaded; SSR test; E2E 17/17 |
| 2026-10-16 | Bipin A + Claude | B3: signed-in intake server-side (Python parser + intent model + scheduler); client INSERT on messages/study_plans revoked, RLS 37/37; demo keeps TS engine |
| 2026-10-16 | Bipin A + Claude | B2: SSE POST /api/v1/sessions/{id}/messages: status/plan/session/block/done/error; plan+reply commit after last block; 15 API tests incl. disconnect + failure |
| 2026-10-16 | Bipin A + Claude | E2/E5: TF-IDF word+char -> LogisticRegression, holdout accuracy 0.75 (rules alone 0.36); threshold swept to 0.15; artifact hash-checked before load; docs/ml-report.md generated |
| 2026-10-16 | Bipin A + Claude | E1: data/intents.csv: 765 synthetic lines, 11 intents, en/Kanglish/Hinglish/script; + 75-line hand-written holdout |
| 2026-10-16 | Bipin A + Claude | E4: Python scheduler port (app/ml/scheduler.py): 22 parity cases incl. 10:40 PM regression match TS step-for-step |
| 2026-10-16 | Bipin A + Claude | E3: Python entities/urgency port (app/ml/parse.py): script + Kanglish/Hinglish, IST deadlines, modes; 40 phrasings match TS exactly |
| 2026-10-16 | Bipin A + Claude | A3: DELETE /api/v1/sessions/{id}: ownership 404, storage objects removed + verified, then row, audit; client DELETE revoked (migration applied, RLS 37/37); 4 API tests with in-memory fakes |
| 2026-10-16 | Bipin A + Claude | A2: savePlan uses insert, not upsert (client lacks UPDATE on most columns); persist.test.ts asserts create -> replan -> create never upserts |
| 2026-10-16 | Bipin A + Claude | A1: `ip_hash` trusts `x-forwarded-for` only with `TRUSTED_PROXY=true` (last hop); 4 new pytest cases; docs + .env.example |
| 2026-10-15 | Bipin A + Claude | Security review; fixed open redirect, crash-plan scheduler, storage upload policy, rate-limit key; added BUILD_PLAN.md and docs/setup/MANUAL_STEPS.md |
| 2026-10-17 | Bipin A + Claude | TEACHER.md T2-T10 built (demand, topics + seat cap, runway, attendance + questions + reports, after-class summary, earnings statement, public profile, account health + appeals, settings), student rewards, reviewer cases, teacher credentials, login evening dial (living), landing auto-replay + cross-browser scroll motion, terms, 404, a11y fixes, token refresh, no-login video. RLS 64/64 live; API 252 + 4 e2e |
| 2026-10-17 | Bipin A + Claude | TEACHER.md saved; T1 done (portal at /teach with own nav Home/Rooms/Earnings/Profile, onboarding: organisation, syllabus subjects, consent, certificate upload, UPI/bank masked, reviewer queue at /review with approve/reject + reason). Teacher UI redesigned (Next room panel, quick New room, Room ready). API DB pool (0.5 s/request, was 1.2-3.4 s). Real-DB tests opt-in (E2E_DB=1). Fixed: teacher email link landed on student onboarding; UPI regex {2,256} broke inserts |
| 2026-10-17 | Bipin A + Claude | Two portals: teacher sign-in/sign-up (/teacher-login, /teacher-signup) and /teacher dashboard (questionnaire, rating, stats, focused subject, earnings + withdrawal request, Create a room); students keep /app with Interested/Join/chat and rate classes after. Landing: dark/light toggle (cookie, no flash), "Tonight" live-class section, teacher CTA. Migration teacher_dashboard. Fixed demo-cookie redirect loop and leaking empty error bar |
| 2026-10-16 | Bipin A + Claude | Class chat moderation bot: local filter (en + Kanglish/Hinglish + kn/hi script, obfuscation-proof, contact details) + LLM for "maybe rude"; 3 warnings = removed; Jitsi moved to a new tab (embed limit), Jitsi chat hidden. API 252 tests |
| 2026-10-16 | Bipin A + Claude | v0.5 live classes MVP: migration (teachers, classes, signups, attendance + internal rooms/warnings/payouts), API service + router (21 rule tests), /app/classes, /app/classes/[id] (Jitsi iframe, CSP frame-src meet.jit.si), /app/teach; RLS 42/42 live. API 208, web 158 |
| 2026-10-09 | Bipin A + Claude | Kannada/Hindi script + Kanglish/Hinglish input with language detection; AI notes route (write → review → translate); Groq models switched to gpt-oss; app UI in kn/hi with Settings switch; Flashcards hydration fix; docs + PDF say Supabase connected. 135 web tests, 17/17 E2E with AI on |
| 2026-10-08 | Bipin A + Claude | Demo packaging (START-DEMO.bat, npm run demo, .env.demo), 17-step E2E smoke (Chrome, 3 screen sizes), chatbot handling for any message + Groq demo route, weak-topic-first scheduling, AA contrast fixes, one source for kn/hi notes, folder reorganised (docs/handbook, docs/setup, docs/features-guide), HANDOFF.md, VibrantLearn_Features.pdf |
| 2026-10-08 | Bipin A + Claude | Monorepo in Code/, CI, Supabase schema + RLS + seed + pgTAP (unapplied), FastAPI core (auth, rate limits, profile, waitlist; 33 tests), landing, auth, onboarding, full demo app (dashboard, sessions, plans, quiz, flashcards, files, settings), local parser + scheduler (73 web tests) |
| 2026-10-08 | Bipin + Claude | Final logo set (wordmark), FRONTEND.md (anti-slop + motion), brand/palette updates |
| 2026-10-08 | Bipin + Claude | Created PRD prompt, SECURITY, CLAUDE, AGENTS, MEMORY, brand guide and logo |
