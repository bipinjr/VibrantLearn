"""Lists must not run one query per row (E2E_DB=1, throwaway database only)."""

from datetime import UTC, datetime, timedelta
from typing import Any

import psycopg
from fastapi.testclient import TestClient
from psycopg.rows import dict_row

from app.core.config import get_settings
from app.services import classes, syllabus, teachers
from tests.fakes import FakeStorage
from tests.test_classes_e2e import Judge, env, move, person, sql  # noqa: F401 - env is a fixture


class CountingConn(psycopg.Connection[dict[str, Any]]):
    count = 0

    def execute(self, *a: Any, **k: Any) -> Any:
        type(self).count += 1
        return super().execute(*a, **k)


def connect() -> CountingConn:
    CountingConn.count = 0
    url = get_settings().database_url.get_secret_value()
    return CountingConn.connect(url, row_factory=dict_row)  # type: ignore[arg-type, return-value]


def add_classes(teacher_id: str, n: int) -> list[str]:
    start = datetime.now(UTC) + timedelta(days=2)
    return [
        str(
            sql(
                "insert into public.classes (teacher_id, subject, topic, starts_at, duration_min) "
                "values (%s, 'Java Programming', 'Inheritance', %s, 60) returning id",
                (teacher_id, start + timedelta(hours=i)),
            )[0][0]
        )
        for i in range(n)
    ]


def make_teacher(name: str) -> str:
    uid, _ = person(name)
    sql(
        "insert into public.teachers (user_id, display_name, submitted_at) values (%s, %s, now())",
        (uid, name),
    )
    return uid


def test_class_list_queries_do_not_grow_with_the_list(env: tuple[TestClient, Judge]) -> None:  # noqa: F811
    t = make_teacher("lister")
    first, second = add_classes(t, 2)
    a, b, c = (person(f"q{i}")[0] for i in range(3))
    for uid in (a, b):
        sql("insert into public.class_signups (class_id, user_id) values (%s, %s)", (first, uid))
    sql("insert into public.class_signups (class_id, user_id) values (%s, %s)", (second, c))
    with connect() as conn:
        rows = {r["id"]: r for r in classes.listing(conn, b)}
        few = CountingConn.count
    # each class keeps its own queue
    assert (rows[first]["interested"], rows[first]["position"]) == (2, 2)
    assert (rows[second]["interested"], rows[second]["position"]) == (1, None)

    add_classes(t, 20)
    with connect() as conn:
        classes.listing(conn, b)
        assert CountingConn.count == few


def test_class_that_settles_in_the_list_keeps_its_counts(env: tuple[TestClient, Judge]) -> None:  # noqa: F811
    cid = add_classes(make_teacher("settler"), 1)[0]
    uid, _ = person("early")
    sql("insert into public.class_signups (class_id, user_id) values (%s, %s)", (cid, uid))
    move(cid, -1)
    with connect() as conn:
        row = next(r for r in classes.listing(conn, uid) if r["id"] == cid)
    assert row["phase"] == "cancelled" and row["cancel_reason"].startswith("Fewer than")
    assert row["interested"] == 1 and row["mine_interested"]


def test_review_queue_reads_all_documents_at_once(env: tuple[TestClient, Judge]) -> None:  # noqa: F811
    boss, _ = person("boss")
    sql("insert into internal.reviewers (user_id) values (%s)", (boss,))
    ids = [make_teacher(f"doc{i}") for i in range(4)]
    for uid in ids:
        for kind, letter in (("degree", "a"), ("staff_id", "b")):
            sql(
                "insert into internal.teacher_documents (user_id, kind, path) values (%s, %s, %s)",
                (uid, kind, f"{uid}/teacher/{letter * 32}.pdf"),
            )
    with connect() as conn:
        out = {t["user_id"]: t for t in teachers.queue(conn, FakeStorage(), boss)}
        assert CountingConn.count == 3  # is this a reviewer, the teachers, their documents
    for uid in ids:
        assert [d["kind"] for d in out[uid]["documents"]] == ["degree", "staff_id"]
        assert all(uid in d["url"] for d in out[uid]["documents"])  # never someone else's file
        assert out[uid]["document_url"] is None


def test_syllabus_pickers_are_cached_but_unknown_subjects_are_not(
    env: tuple[TestClient, Judge],  # noqa: F811
) -> None:
    syllabus.clear()
    with connect() as conn:
        first = syllabus.subjects(conn)
        topics = syllabus.topics_for(conn, first[0])
        topics[0]["topic"] = "changed by a caller"
        assert syllabus.subjects(conn) == first
        assert syllabus.topics_for(conn, first[0])[0]["topic"] != "changed by a caller"
        assert CountingConn.count == 2
        assert syllabus.topics_for(conn, "Astrology") == []
        assert syllabus.topics_for(conn, "Astrology") == []
        assert CountingConn.count == 4
    syllabus.clear()
