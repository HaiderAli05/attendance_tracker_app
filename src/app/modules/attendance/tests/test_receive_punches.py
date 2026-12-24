async def test_punches_are_saved_once(client, admin_headers, device):
    params = {"SN": device["serial_number"], "table": "ATTLOG", "Stamp": "1"}
    body = "7\t2026-12-23 08:00:00\t0\t1\n7\t2026-12-23 17:00:00\t1\t1\n"
    for _ in range(2):
        r = await client.post("/iclock/cdata", params=params, content=body)
        assert r.text == "OK: 2"
    r = await client.get("/api/v1/attendance", headers=admin_headers)
    assert [p["status_label"] for p in r.json()["items"]] == ["check_out", "check_in"]


async def test_filter_by_device(client, admin_headers, device):
    await client.post("/iclock/cdata", content="7\t2026-12-24 08:00:00\t0\t1",
                      params={"SN": device["serial_number"], "table": "ATTLOG"})
    r = await client.get("/api/v1/attendance", headers=admin_headers,
                         params={"device_id": device["id"]})
    assert r.json()["total"] == 1
    r = await client.get("/api/v1/attendance", headers=admin_headers,
                         params={"device_id": 999})
    assert r.json()["total"] == 0