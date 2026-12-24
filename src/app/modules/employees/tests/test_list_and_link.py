async def test_list_and_link(client, admin_headers, device):
    emp = await client.post("/api/v1/employees", headers=admin_headers,
                            json={"code": "E1", "full_name": "Ali"})
    r = await client.get("/api/v1/employees", headers=admin_headers)
    assert r.json()["items"][0]["code"] == "E1"
    assert r.json()["total"] == 1

    await client.post("/iclock/cdata", content="PIN=7\tName=AliOnDevice",
                      params={"SN": device["serial_number"], "table": "USERINFO"})
    
    r = await client.put(f"/api/v1/employees/{emp.json()['id']}/device-users",
                         headers=admin_headers, json={"device_id": device["id"], "pin": "7"})
    assert r.status_code == 204

    await client.post("/iclock/cdata", content="7\t2026-12-24 08:00:00\t0\t1",
                      params={"SN": device["serial_number"], "table": "ATTLOG"})
    r = await client.get("/api/v1/attendance", headers=admin_headers)
    assert r.json()["items"][0]["name"] == "Ali"


async def test_unknown_pin_is_rejected(client, admin_headers, device):
    emp = await client.post("/api/v1/employees", headers=admin_headers,
                            json={"code": "E2", "full_name": "Sara"})
    r = await client.put(f"/api/v1/employees/{emp.json()['id']}/device-users",
                         headers=admin_headers, json={"device_id": device["id"], "pin": "999"})
    assert r.status_code == 404


async def test_unknown_employee_is_rejected(client, admin_headers, device):
    r = await client.put("/api/v1/employees/9999/device-users", headers=admin_headers,
                         json={"device_id": device["id"], "pin": "7"})
    assert r.status_code == 404