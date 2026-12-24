async def test_commands_are_sent_once_and_completed(client, admin_headers, device):
    params = {"SN": device["serial_number"]}
    first = (await client.get("/iclock/getrequest", params=params)).text
    assert "DATA QUERY USERINFO" in first
    assert (await client.get("/iclock/getrequest", params=params)).text == "OK"

    await client.post("/iclock/devicecmd", params=params,
                      content=f"ID={first.split(':')[1]}&Return=0&CMD=DATA")
    r = await client.get(f"/api/v1/devices/{device['id']}/commands", headers=admin_headers)
    assert "success" in [c["status"] for c in r.json()]