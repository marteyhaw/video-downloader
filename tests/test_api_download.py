"""Integration tests for download and job endpoints."""


async def test_download_rejects_invalid_url(test_client):
    body = {
        "item_id": "abc",
        "title": "Test",
        "url": "ftp://bad.com/file.mp4",
        "ext": "mp4",
        "source": "ytdlp",
    }
    resp = await test_client.post("/api/download", json=body)
    assert resp.status_code == 422


async def test_download_rejects_empty_url(test_client):
    body = {
        "item_id": "abc",
        "title": "Test",
        "url": "",
        "ext": "mp4",
        "source": "ytdlp",
    }
    resp = await test_client.post("/api/download", json=body)
    assert resp.status_code == 422


async def test_job_not_found(test_client):
    resp = await test_client.get("/api/jobs/nonexistent-id")
    assert resp.status_code == 404
    assert "not found" in resp.json()["detail"].lower()


async def test_filename_check_valid(test_client):
    resp = await test_client.get("/api/download/filename-check?filename=test-video.mp4")
    assert resp.status_code == 200
    data = resp.json()
    assert "requested" in data
    assert "exists" in data
    assert "suggested" in data


async def test_filename_check_empty_rejected(test_client):
    resp = await test_client.get("/api/download/filename-check?filename=")
    assert resp.status_code == 422
