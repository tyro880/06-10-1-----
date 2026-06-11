import pytest


async def get_auth_headers(client) -> dict:
    await client.post("/api/v1/auth/register", json={
        "username": "diaguser",
        "email": "diag@example.com",
        "password": "test123456",
    })
    response = await client.post("/api/v1/auth/login", json={
        "username": "diaguser",
        "password": "test123456",
    })
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.mark.asyncio
async def test_upload_diagnosis(client):
    headers = await get_auth_headers(client)
    # Create a fake image file
    fake_image = b'\x89PNG\r\n\x1a\n' + b'\x00' * 100
    response = await client.post(
        "/api/v1/diagnosis/upload",
        headers=headers,
        files={"file": ("test.png", fake_image, "image/png")},
    )
    assert response.status_code == 201
    data = response.json()
    assert data["status"] == "completed"
    assert data["top1_disease"] is not None
    assert data["top1_confidence"] is not None
    assert data["inference_time_ms"] is not None


@pytest.mark.asyncio
async def test_diagnosis_history(client):
    headers = await get_auth_headers(client)
    response = await client.get("/api/v1/diagnosis/history", headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert "items" in data
    assert "total" in data


@pytest.mark.asyncio
async def test_upload_non_image(client):
    headers = await get_auth_headers(client)
    response = await client.post(
        "/api/v1/diagnosis/upload",
        headers=headers,
        files={"file": ("test.txt", b"not an image", "text/plain")},
    )
    assert response.status_code == 400
