async def test_register_device(client, admin_headers, device):
    body = {"serial_number": device["serial_number"], "name": "Again"}
    r = await client.post("/api/v1/devices", headers=admin_headers, json=body)
    assert r.status_code == 409
    assert (await client.post("/api/v1/devices", json=body)).status_code == 401