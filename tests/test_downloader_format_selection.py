"""Regression: the audio sub-selector must be parenthesized so its internal
`/` fallback does not drop the chosen video format (X.com audio reports
`acodec=unknown`, so `bestaudio[acodec^=mp4a]` matches nothing and an
ungrouped fallback would otherwise select an audio-only stream)."""

from pathlib import Path

import pytest

from backend.models.schemas import DownloadRequest
from backend.services.download import strategies


def _capture_format(monkeypatch, **req_kwargs) -> tuple[DownloadRequest, dict[str, str]]:
    captured: dict[str, str] = {}

    class FakeYDL:
        def __init__(self, opts):
            captured["format"] = opts["format"]

        def __enter__(self):
            return self

        def __exit__(self, *exc):
            return False

        def download(self, urls):
            pass

    monkeypatch.setattr(strategies.yt_dlp, "YoutubeDL", FakeYDL)
    monkeypatch.setattr(strategies, "resolve_file_by_stem", lambda p: p)
    monkeypatch.setattr(strategies, "validate_url", lambda url: None)

    defaults = {
        "item_id": "x",
        "title": "Test",
        "url": "https://x.com/u/status/1",
        "source": "ytdlp",
        "page_url": "https://x.com/u/status/1",
        "container": "mp4",
        "include_audio": True,
    }
    defaults.update(req_kwargs)
    req = DownloadRequest(**defaults)
    return req, captured


@pytest.mark.asyncio
async def test_ytdlp_format_groups_audio_fallback(monkeypatch):
    req, captured = _capture_format(monkeypatch, format_id="hls-892")
    await strategies._download_ytdlp(req, Path("out.mp4"))
    assert captured["format"] == "hls-892+(bestaudio[acodec^=mp4a]/bestaudio)/best"
    # The video format id must stay bound to the merge, never split off by the
    # inner audio `/` fallback into an audio-only selection.
    assert "hls-892+bestaudio[acodec^=mp4a]/bestaudio/best" not in captured["format"]


@pytest.mark.asyncio
async def test_playwright_hls_format_groups_audio_fallback(monkeypatch):
    req, captured = _capture_format(monkeypatch, source="playwright", ext="m3u8")
    await strategies._download_playwright_hls(req, Path("out.mp4"))
    assert captured["format"] == "bestvideo+(bestaudio[acodec^=mp4a]/bestaudio)/best"
