"""Signing many links takes one request, and each link keeps its own path and filename."""

import json

import httpx
import pytest

from app.core.errors import ApiError
from app.core.storage import SupabaseStorage


def store(reply: list[dict[str, str | None]], seen: list[httpx.Request]) -> SupabaseStorage:
    s = SupabaseStorage("https://x.supabase.co", "sb_secret_test")

    def handle(r: httpx.Request) -> httpx.Response:
        seen.append(r)
        return httpx.Response(200, json=reply)

    s.http = httpx.Client(transport=httpx.MockTransport(handle))
    return s


def test_many_links_one_request() -> None:
    seen: list[httpx.Request] = []
    s = store(
        [
            {"path": "u/b.pdf", "signedURL": "/object/sign/user-files/u/b.pdf?token=2"},
            {"path": "u/a.pdf", "signedURL": "/object/sign/user-files/u/a.pdf?token=1"},
        ],
        seen,
    )  # fmt: skip
    urls = s.signed_download_urls(
        [("u/a.pdf", "degree.pdf"), ("u/b.pdf", "staff id.pdf"), ("u/a.pdf", "document.pdf")], 600
    )
    base = "https://x.supabase.co/storage/v1/object/sign/user-files/u"
    assert urls == [
        f"{base}/a.pdf?token=1&download=degree.pdf",
        f"{base}/b.pdf?token=2&download=staff%20id.pdf",
        f"{base}/a.pdf?token=1&download=document.pdf",
    ]
    assert len(seen) == 1 and seen[0].url.path == "/storage/v1/object/sign/user-files"
    assert json.loads(seen[0].content) == {"expiresIn": 600, "paths": ["u/a.pdf", "u/b.pdf"]}


def test_a_missing_file_is_an_error_not_a_broken_link() -> None:
    s = store([{"path": "u/a.pdf", "signedURL": None, "error": "not found"}], [])
    with pytest.raises(ApiError):
        s.signed_download_urls([("u/a.pdf", "a.pdf")], 600)


def test_nothing_to_sign_makes_no_request() -> None:
    seen: list[httpx.Request] = []
    assert store([], seen).signed_download_urls([], 600) == [] and not seen
