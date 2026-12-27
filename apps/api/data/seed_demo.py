# ruff: noqa: E501 - long SQL lines
"""Rebuild the two shared demo accounts and their sample data. Safe to run again before a showcase.

    cd apps/api && uv run python -m data.seed_demo            # delete the demo users, create them fresh
    cd apps/api && uv run python -m data.seed_demo --remove   # delete the demo users and stop

Only ever touches users whose email is in demo_emails() below (all @example.com, a domain reserved
for examples, so no real person can own one). Everything they own is deleted with them.
Plans, notes, quizzes and file text come from the app's own pipeline; past classes, ratings,
earnings and points are sample rows. Passwords are read from apps/web/.env.local
(DEMO_STUDENT_PASSWORD, DEMO_TEACHER_PASSWORD) and never printed.
"""

import argparse
import json
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import httpx
from psycopg.types.json import Jsonb

from app.core.auth_admin import SupabaseAuthAdmin, get_auth_admin
from app.core.db import connect
from app.core.storage import get_storage
from app.llm.client import get_llm
from app.services import classes, demand, files, messages, process, rewards, teachers

STUDENT, TEACHER = "demo.student@example.com", "demo.teacher@example.com"
PEERS = [
    "asha", "bharath", "chaitra", "deepak", "farhan", "gowri",
    "harish", "isha", "kiran", "lavanya", "manoj", "nisha",
]  # fmt: skip
DBMS, JAVA, OS = "Database Management Systems", "Java Programming", "Operating Systems"
IST = timedelta(minutes=330)
NOTES = """Unit 3: Normalization (class notes)

Normalization organises the columns of a table so that each fact is stored once. It removes
insertion, update and deletion anomalies.

First normal form (1NF): every cell holds a single value and there are no repeating groups.
A student row with the phone column "98450, 99001" breaks 1NF. Give each phone its own row.

Second normal form (2NF): the table is in 1NF and no non-key column depends on only part of a
composite key. In Marks(student_id, subject_id, subject_name, marks), subject_name depends only on
subject_id, so it moves to a Subject table.

Third normal form (3NF): the table is in 2NF and no non-key column depends on another non-key
column. In Student(id, name, dept_id, dept_name), dept_name depends on dept_id, so it moves out.

Boyce-Codd normal form (BCNF): for every functional dependency X -> Y, X is a super key. It is
stricter than 3NF and matters when a table has overlapping candidate keys.

Exam tip from class: always write the functional dependencies first, then name the normal form.
"""


def demo_emails() -> list[str]:
    return [STUDENT, TEACHER, *(f"demo.{p}@example.com" for p in PEERS)]


def ist(days: int, hour: int, now: datetime) -> datetime:
    """`hour`:00 India time, `days` days from today."""
    local = (now + IST).replace(hour=hour, minute=0, second=0, microsecond=0)
    return local + timedelta(days=days) - IST


def passwords() -> dict[str, str]:
    env = Path(__file__).resolve().parents[2] / "web" / ".env.local"
    pairs = (ln.split("=", 1) for ln in env.read_text(encoding="utf-8").splitlines() if "=" in ln)
    vals = {k.strip(): v.strip().strip("\"'") for k, v in pairs}
    out = {}
    for role, email in (("STUDENT", STUDENT), ("TEACHER", TEACHER)):
        if (
            vals.get(f"DEMO_{role}_EMAIL") != email
            or len(vals.get(f"DEMO_{role}_PASSWORD", "")) < 12
        ):
            raise SystemExit(
                f"Set DEMO_{role}_EMAIL={email} and a 12+ character DEMO_{role}_PASSWORD in {env}"
            )
        out[email] = vals[f"DEMO_{role}_PASSWORD"]
    return out


def remove(conn: classes.Conn) -> None:
    rows = conn.execute(
        "select id from auth.users where lower(email) = any(%s)", (demo_emails(),)
    ).fetchall()
    storage, admin = get_storage(), get_auth_admin()
    for r in rows:
        if paths := storage.list_all(f"{r['id']}/"):
            storage.delete(paths)
        admin.delete_user(str(r["id"]))  # cascades to every table
    print(f"removed {len(rows)} demo users")


def create_users(pw: dict[str, str]) -> dict[str, str]:
    admin = get_auth_admin()
    assert isinstance(admin, SupabaseAuthAdmin)
    ids = {}
    for email in demo_emails():
        body: dict[str, Any] = {"email": email, "email_confirm": True}
        if email in pw:  # sample classmates get no password, so nobody can sign in as them
            body["password"] = pw[email]
        r = admin.http.post(f"{admin.base}/users", json=body)
        if r.status_code >= 400:
            raise SystemExit(f"creating {email} failed: {r.status_code} {r.json().get('msg')}")
        ids[email] = str(r.json()["id"])
    return ids


def profile(conn: classes.Conn, uid: str, username: str, name: str) -> None:
    conn.execute(
        "insert into public.profiles (id, username, full_name, course, semester, scheme, formats, consent_at, onboarded_at) "
        "values (%s, %s, %s, 'BCA', 3, 'SEP', '{notes,quiz,flashcards}', now(), now()) "
        "on conflict (id) do update set username = excluded.username, full_name = excluded.full_name, course = excluded.course, "
        "semester = excluded.semester, scheme = excluded.scheme, formats = excluded.formats, consent_at = now(), onboarded_at = now()",
        (uid, username, name),
    )


def ask(uid: str, sid: str, text: str, now: datetime | None = None) -> None:
    """Send one chat message through the real pipeline."""
    events = list(messages.stream(connect, get_llm(), uid, sid, text, "en", None, now))
    if not events or not events[-1].startswith("event: done"):
        raise SystemExit(f"{text!r} did not finish: {events[-1:]}")


def session(conn: classes.Conn, uid: str) -> str:
    r = conn.execute(
        "insert into public.study_sessions (user_id) values (%s) returning id", (uid,)
    ).fetchone()
    assert r is not None
    conn.commit()
    return str(r["id"])


def history(
    conn: classes.Conn, uid: str, days: int, now: datetime, plan_id: str | None = None
) -> None:
    """Study activity on each of the last `days` days: checkpoints, one quiz, some flashcards."""
    sid = None
    if plan_id is None:
        sid = session(conn, uid)
        r = conn.execute(
            "insert into public.study_plans (session_id, user_id, subject, deadline_at, mode, hours_available, language, style, plan, cache_key) "
            "values (%s, %s, %s, %s, 'crash', 2, 'en', 'short', %s, 'demo') returning id",
            (sid, uid, DBMS, ist(3, 10, now), Jsonb({"steps": [], "weak": ["normalization"]})),
        ).fetchone()
        assert r is not None
        plan_id = str(r["id"])
    content = {}
    for kind in ("quiz", "flashcards"):
        r = conn.execute(
            "insert into public.generated_content (user_id, topic, kind, language, payload, cache_key) "
            "values (%s, %s, %s, 'en', '{}', 'demo') returning id",
            (uid, DBMS, kind),
        ).fetchone()
        assert r is not None
        content[kind] = r["id"]
    for d in range(days):
        at = min(ist(-d, 20, now), now - timedelta(minutes=5)) if d == 0 else ist(-d, 20, now)
        for i in range(3):
            conn.execute(
                "insert into public.plan_checkpoints (plan_id, user_id, ord, title, done_at) values (%s, %s, %s, 'Checkpoint', %s)",
                (plan_id, uid, 100 + d * 3 + i, at),
            )
        conn.execute(
            "insert into public.quiz_attempts (user_id, content_id, created_at, answers, score, total) values (%s, %s, %s, '{}', %s, 5)",
            (uid, content["quiz"], at, 3 + d % 3),
        )
        for i in range(6):
            conn.execute(
                "insert into public.flashcard_reviews (user_id, content_id, created_at, card_idx) values (%s, %s, %s, %s)",
                (uid, content["flashcards"], at, d * 6 + i),
            )
    conn.commit()


def seed_student(conn: classes.Conn, uid: str, now: datetime) -> None:
    profile(conn, uid, "demo.student", "Demo Student")
    conn.commit()

    dbms = session(conn, uid)
    # Asked two days ago, so the plan is already part-way through when the examiner opens it.
    ask(
        uid,
        dbms,
        "DBMS internal in 5 days, 2 hours a day, normalization weak",
        now - timedelta(days=2),
    )
    ask(uid, dbms, "explain normalization in kannada")
    ask(uid, dbms, "quiz me on dbms")
    java = session(conn, uid)
    ask(
        uid,
        java,
        "Java internal in 6 days, 2 hours a day, multithreading weak",
        now - timedelta(days=1),
    )
    ask(uid, java, "important questions for java")
    ask(uid, java, "flashcards for java")
    os_ = session(conn, uid)
    ask(uid, os_, "Operating Systems semester exam in 12 days, 2 hours a day, deadlock weak")

    plans = conn.execute(
        "select id, subject, plan from public.study_plans where user_id = %s", (uid,)
    ).fetchall()
    if len(plans) != 3:
        raise SystemExit(f"expected 3 plans, got {len(plans)}")
    for p in plans:
        for s in p["plan"]["steps"]:
            s["done"] = datetime.fromisoformat(s.get("end") or s["start"]) < now
        conn.execute(
            "update public.study_plans set plan = %s where id = %s", (Jsonb(p["plan"]), p["id"])
        )
    history(conn, uid, 6, now, next(str(p["id"]) for p in plans if p["subject"] == DBMS))

    data = NOTES.encode()
    up = files.create_upload(
        conn, get_storage(), uid, dbms, "DBMS_Unit3_Normalization.txt", len(data)
    )
    r = httpx.put(
        up["upload_url"], content=data, headers={"content-type": up["content_type"]}, timeout=30
    )
    r.raise_for_status()
    done = process.process(conn, get_storage(), uid, up["file_id"])
    if done["status"] != "ready":
        raise SystemExit(f"notes upload ended as {done}")
    ask(uid, dbms, "what is 2NF according to @DBMS_Unit3_Normalization.txt")
    rewards.set_optin(conn, uid, True)


def seed_peers(conn: classes.Conn, ids: list[str], now: datetime) -> None:
    for i, (name, uid) in enumerate(zip(PEERS, ids, strict=True)):
        profile(conn, uid, f"demo.{name}", f"{name.title()} (sample)")
        history(conn, uid, 1 + i % 5, now)
        if i < 7:
            rewards.set_optin(conn, uid, True)
    for uid in ids[:8]:  # a second subject for the teacher's demand board
        sid = session(conn, uid)
        conn.execute(
            "insert into public.study_plans (session_id, user_id, subject, deadline_at, mode, hours_available, language, style, plan, cache_key) "
            "values (%s, %s, %s, %s, 'crash', 2, 'en', 'short', %s, 'demo')",
            (sid, uid, JAVA, ist(2, 10, now), Jsonb({"steps": [], "weak": ["synchronization"]})),
        )
    conn.commit()


def seed_teacher(
    conn: classes.Conn, uid: str, student: str, peers: list[str], now: datetime
) -> None:
    classes.apply(
        conn,
        uid,
        {
            "display_name": "Demo Teacher",
            "bio": "Sample account. Small evening classes on DBMS and Java, with past-paper questions at the end.",
            "subjects": [DBMS, JAVA],
            "organisation": "KLE Society's S. Nijalingappa College",
            "institution_code": "",
            "qualification": "MCA",
            "experience_years": 6,
            "languages": ["en", "kn"],
            "preferred_days": ["mon", "wed", "fri"],
            "preferred_slots": ["7-8pm", "8-9pm"],
            "levels": ["exam_prep"],
        },
    )
    conn.execute(
        "update public.teachers set status = 'verified', verified_at = now() where user_id = %s",
        (uid,),
    )
    teachers.set_payout(conn, uid, {"method": "upi", "upi_id": "demo.teacher@example"})

    def topic(subject: str, name: str) -> list[str]:
        ids = [t["id"] for t in classes.topics_for(conn, subject) if t["topic"] == name]
        assert ids, name
        return ids

    p = classes.payout(0)
    past = [
        (24, DBMS, "ER diagrams", "paid"),
        (18, JAVA, "Inheritance and its types", "paid"),
        (11, DBMS, "SQL queries: joins, grouping, subqueries", "paid"),
        (6, JAVA, "Exception handling", "to_be_paid"),
        (2, DBMS, "Normal forms 1NF to BCNF", "to_be_paid"),
    ]
    for n, (days, subject, name, status) in enumerate(past):
        start = ist(-days, 19, now)
        r = conn.execute(
            "insert into public.classes (teacher_id, created_at, subject, topic, level, starts_at, duration_min, status, teacher_joined_at, topic_ids) "
            "values (%s, %s, %s, %s, 'exam_prep', %s, 60, 'done', %s, %s) returning id",
            (
                uid,
                start - timedelta(days=1),
                subject,
                name,
                start,
                start - timedelta(minutes=4),
                topic(subject, name),
            ),
        ).fetchone()
        assert r is not None
        cid = r["id"]
        conn.execute(
            "insert into public.class_attendance (class_id, user_id, joined_at, role) values (%s, %s, %s, 'teacher')",
            (cid, uid, start - timedelta(minutes=4)),
        )
        seated = [*peers[: 10 + n % 3], *([student] if n == len(past) - 1 else [])]
        for i, s in enumerate(seated):
            conn.execute(
                "insert into public.class_signups (class_id, user_id, created_at) values (%s, %s, %s)",
                (cid, s, start - timedelta(hours=5, minutes=-i)),
            )
            conn.execute(
                "insert into public.class_attendance (class_id, user_id, joined_at, role) values (%s, %s, %s, 'student')",
                (cid, s, start + timedelta(seconds=20 * i)),
            )
            if i < 8:
                conn.execute(
                    "insert into internal.class_ratings (class_id, user_id, created_at, stars) values (%s, %s, %s, %s)",
                    (cid, s, start + timedelta(hours=1), 4 if (i + n) % 3 == 0 else 5),
                )
        conn.execute(
            "insert into internal.teacher_payouts (class_id, teacher_id, created_at, gross_paise, fee_paise, net_paise, students, status) "
            "values (%s, %s, %s, %s, %s, %s, %s, %s)",
            (
                cid,
                uid,
                start + timedelta(hours=1),
                p["gross_paise"],
                p["fee_paise"],
                p["net_paise"],
                len(seated),
                status,
            ),
        )
    conn.commit()

    upcoming = [
        (1, 19, DBMS, "Concurrency control", 12),
        (2, 20, JAVA, "Synchronization", 11),
        (4, 19, DBMS, "Recovery and deadlocks", 6),
    ]
    for days, hour, subject, name, interested in upcoming:
        cid = classes.create(
            conn,
            uid,
            subject,
            name,
            "exam_prep",
            ist(days, hour, now),
            60,
            topic_ids=topic(subject, name),
        )
        for s in peers[:interested]:
            classes.interest(conn, s, cid, True)


def main() -> None:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("--remove", action="store_true", help="delete the demo users and stop")
    only_remove = ap.parse_args().remove
    pw = {} if only_remove else passwords()
    now = datetime.now(UTC)
    with connect() as conn:
        remove(conn)
        if only_remove:
            return
        ids = create_users(pw)
        peers = [ids[f"demo.{p}@example.com"] for p in PEERS]
        seed_peers(conn, peers, now)
        print("sample classmates ready")
        seed_teacher(conn, ids[TEACHER], ids[STUDENT], peers, now)
        print("demo teacher ready")
        seed_student(conn, ids[STUDENT], now)
        print("demo student ready")
        # Self-check: the screens the showcase opens must not be empty.
        got = {
            "demand": [d["subject"] for d in demand.board(conn, ids[TEACHER], [DBMS, JAVA])],
            "streak": rewards.mine(conn, ids[STUDENT])["streak"],
            "leaderboard": rewards.leaderboard(conn, ids[STUDENT])["players"],
        }
        print(json.dumps(got))
        assert set(got["demand"]) == {DBMS, JAVA} and got["streak"] >= 6 and got["leaderboard"] >= 8


if __name__ == "__main__":
    main()
