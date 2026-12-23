async def test_list_punches_empty(client, admin_headers):
    r = await client.get("/api/v1/attendance", headers=admin_headers)
    assert r.status_code == 200
    assert r.json()["items"] == []