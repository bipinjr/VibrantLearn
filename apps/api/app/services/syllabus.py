"""Syllabus topics from public.syllabus_topics: the data the scheduler and content run on.

Subjects are rows, not code (ARCHITECTURE.md §4). The newest version of each subject wins.
Cached in memory for 10 minutes per warm instance; the syllabus changes only through migrations.
"""

import time
from typing import Any

import psycopg

from app.ml.scheduler import Topic

_TTL_S = 600
_cache: tuple[float, dict[str, list[Topic]]] | None = None
# The teacher portal's two pickers. Shared reference data only: never put a user's rows in here.
_subjects: tuple[float, list[str]] | None = None
_topics: dict[str, tuple[float, list[dict[str, Any]]]] = {}

_SQL = """
select s.subject, t.unit, t.unit_title, t.topic, t.weightage, t.difficulty, t.est_minutes,
       t.subtopics
from public.syllabus_topics t
join public.syllabi s on s.id = t.syllabus_id
where s.version = (select max(s2.version) from public.syllabi s2 where s2.subject = s.subject)
order by s.subject, t.unit, t.ord
"""


def load(conn: psycopg.Connection[dict[str, Any]]) -> dict[str, list[Topic]]:
    global _cache
    if _cache and time.monotonic() - _cache[0] < _TTL_S:
        return _cache[1]
    out: dict[str, list[Topic]] = {}
    for r in conn.execute(_SQL).fetchall():
        out.setdefault(str(r["subject"]), []).append(
            Topic(
                subject=str(r["subject"]),
                unit=int(r["unit"]),
                unit_title=str(r["unit_title"]),
                topic=str(r["topic"]),
                weightage=int(r["weightage"]),
                difficulty=int(r["difficulty"]),
                minutes=int(r["est_minutes"]),
                subtopics=tuple(r["subtopics"] or ()),
            )
        )
    _cache = (time.monotonic(), out)
    return out


def subjects(conn: psycopg.Connection[dict[str, Any]]) -> list[str]:
    global _subjects
    if _subjects and time.monotonic() - _subjects[0] < _TTL_S:
        return list(_subjects[1])
    rows = conn.execute("select distinct subject from public.syllabi order by subject").fetchall()
    out = [str(r["subject"]) for r in rows]
    if out:
        _subjects = (time.monotonic(), out)
    return list(out)


def topics_for(conn: psycopg.Connection[dict[str, Any]], subject: str) -> list[dict[str, Any]]:
    """Syllabus topics of a subject (newest syllabus version), for picking 1-4 per class."""
    hit = _topics.get(subject)
    if hit and time.monotonic() - hit[0] < _TTL_S:
        return [dict(t) for t in hit[1]]
    rows = conn.execute(
        "select t.id, t.unit, t.unit_title, t.topic from public.syllabus_topics t "
        "join public.syllabi s on s.id = t.syllabus_id where s.subject = %s "
        "and s.version = (select max(version) from public.syllabi where subject = %s) "
        "order by t.unit, t.ord",
        (subject, subject),
    ).fetchall()
    out = [
        {"id": str(r["id"]), "unit": r["unit"], "unit_title": r["unit_title"], "topic": r["topic"]}
        for r in rows
    ]
    if out:  # an unknown subject is never stored, so made-up names can't fill the memory
        _topics[subject] = (time.monotonic(), out)
    return [dict(t) for t in out]


def clear() -> None:
    global _cache, _subjects
    _cache = _subjects = None
    _topics.clear()
