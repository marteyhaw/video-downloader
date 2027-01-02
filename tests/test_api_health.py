"""Integration tests for the health endpoint."""

from unittest.mock import patch


async def test_health_returns_ok(test_client):
    response = await test_client.get("/api/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert "ffmpeg_available" in data
    assert "downloads_dir" in data
    assert "database_path" in data


async def test_health_reflects_ffmpeg_availability(test_client):
    with patch("backend.main.check_ffmpeg", return_value=False):
        data = (await test_client.get("/api/health")).json()
        assert data["ffmpeg_available"] is False

    with patch("backend.main.check_ffmpeg", return_value=True):
        data = (await test_client.get("/api/health")).json()
        assert data["ffmpeg_available"] is True
