import pytest


async def get_auth_headers(client) -> dict:
    await client.post("/api/v1/auth/register", json={
        "username": "sensoruser",
        "email": "sensor@example.com",
        "password": "test123456",
    })
    response = await client.post("/api/v1/auth/login", json={
        "username": "sensoruser",
        "password": "test123456",
    })
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.mark.asyncio
async def test_create_device(client):
    headers = await get_auth_headers(client)
    response = await client.post("/api/v1/sensors/devices", headers=headers, json={
        "device_name": "田间站-A01",
        "device_type": "weather_station",
        "location_lat": 36.6512,
        "location_lng": 117.1201,
        "region": "山东省济南市",
    })
    assert response.status_code == 201
    data = response.json()
    assert data["device_name"] == "田间站-A01"


@pytest.mark.asyncio
async def test_submit_readings(client):
    headers = await get_auth_headers(client)
    # First create a device
    device_resp = await client.post("/api/v1/sensors/devices", headers=headers, json={
        "device_name": "Test Device",
        "device_type": "sensor",
    })
    device_id = device_resp.json()["id"]
    # Submit readings
    response = await client.post("/api/v1/sensors/readings", headers=headers, json={
        "readings": [
            {"device_id": device_id, "temperature": 28.5, "humidity": 72.3, "soil_moisture": 45.0},
            {"device_id": device_id, "temperature": 29.1, "humidity": 70.8, "soil_moisture": 44.2},
        ]
    })
    assert response.status_code == 201
    assert len(response.json()) == 2


@pytest.mark.asyncio
async def test_list_devices(client):
    headers = await get_auth_headers(client)
    response = await client.get("/api/v1/sensors/devices", headers=headers)
    assert response.status_code == 200
