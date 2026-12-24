async def register(client, headers, serial, **extra):
    body = {"serial_number": serial, "name": serial, **extra}
    return await client.post("/api/v1/devices", headers=headers, json=body)


async def test_exit_machine_always_means_check_out(client, admin_headers):
    r = await register(client, admin_headers, "OUT1", direction="out", ip_address="127.0.0.1")
    assert r.status_code == 201
    await client.post("/iclock/cdata", params={"SN": "OUT1", "table": "ATTLOG"},
                      content="7\t2026-12-24 17:00:00\t0\t1")
    r = await client.get("/api/v1/attendance", headers=admin_headers)
    assert r.json()["items"][0]["status_label"] == "check_out"


async def test_wrong_ip_is_refused_until_updated(client, admin_headers):
    r = await register(client, admin_headers, "IN1", direction="in", ip_address="10.0.0.9")
    assert (await client.get("/iclock/cdata", params={"SN": "IN1"})).status_code == 403
    await client.patch(f"/api/v1/devices/{r.json()['id']}", headers=admin_headers,
                       json={"ip_address": "127.0.0.1"})
    assert (await client.get("/iclock/cdata", params={"SN": "IN1"})).status_code == 200