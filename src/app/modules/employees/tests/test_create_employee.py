async def test_create_employee(client, admin_headers):
    body = {"code": "E1", "full_name": "Ali"}
    r = await client.post("/api/v1/employees", headers=admin_headers, json=body)
    assert r.status_code == 201
    r = await client.post("/api/v1/employees", headers=admin_headers, json=body)
    assert r.status_code == 409