async def test_rejected_lines_are_listed(client, admin_headers, device):
    await client.post("/iclock/cdata", content="garbage",
                      params={"SN": device["serial_number"], "table": "ATTLOG"})
    r = await client.get("/api/v1/attendance/rejected", headers=admin_headers)
    assert r.json()[0]["line"] == "garbage"


async def test_ping(client, device):
    r = await client.get("/iclock/ping", params={"SN": device["serial_number"]})
    assert r.text == "OK"