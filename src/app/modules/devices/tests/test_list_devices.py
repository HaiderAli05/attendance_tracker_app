async def test_list_devices(client, admin_headers, device):
    r = await client.get("/api/v1/devices", headers=admin_headers)
    assert r.status_code == 200
    assert [d["serial_number"] for d in r.json()] == [device["serial_number"]]