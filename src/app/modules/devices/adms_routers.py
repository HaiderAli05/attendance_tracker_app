# app/routers/iclock.py
from datetime import datetime
from fastapi import APIRouter, Request, Response, Query, HTTPException
from src.app.core.config import settings

router = APIRouter(prefix="/iclock", tags=["ZKTeco Device"])

ALLOWED_SERIALS = settings.ALLOWED_SERIALS
RECOVERED_DEVICES: set[str] = set()

def _check_device(sn: str):
    if sn not in ALLOWED_SERIALS:
        raise HTTPException(status_code=403, detail="Unknown device")


@router.get("/cdata")
async def handshake(SN: str = Query(...)):
    """Device calls this on boot to ask for server config."""
    _check_device(SN)
    config = (
        f"GET OPTION FROM: {SN}\n"
        # "ATTLOGStamp=0\n"
        # "OPERLOGStamp=0\n"
        "ErrorDelay=60\n"
        "Delay=30\n"
        "TransTimes=00:00;14:00\n"
        "TransInterval=1\n"
        "TransFlag=TransData AttLog OpLog\n"
        "Realtime=1\n"
        "Encrypt=0\n"
    )
    return Response(content=config, media_type="text/plain")


# @router.post("/cdata")
# async def receive_data(request: Request, SN: str = Query(...), table: str = Query("")):
#     """Device pushes attendance logs (table=ATTLOG) here."""
#     _check_device(SN)
#     body = (await request.body()).decode("utf-8", errors="ignore")

#     if table == "ATTLOG":
#         records = []
#         for line in body.strip().splitlines():
#             # PIN \t Timestamp \t Status \t Verify \t Workcode ...
#             parts = line.split("\t")
#             if len(parts) < 4:
#                 continue
#             records.append({
#                 "device_sn": SN,
#                 "pin": parts[0],
#                 "punched_at": datetime.strptime(parts[1], "%Y-%m-%d %H:%M:%S"),
#                 "status": int(parts[2]),   # check-in / check-out code
#                 "verify": int(parts[3]),   # fingerprint / face / card
#             })
#         # TODO: bulk insert with ON CONFLICT DO NOTHING
#         # await save_punches(records)
#         print(f"Received {len(records)} attendance records from device {SN}")
#         print(records)

#     # The device expects this exact reply or it will resend
#     return Response(content="OK", media_type="text/plain")


@router.post("/cdata")
async def receive_data(request: Request, SN: str = Query(...), table: str = Query("")):
    """Device pushes attendance logs (table=ATTLOG) here."""
    _check_device(SN)
    
    raw_bytes = await request.body()
    body = raw_bytes.decode("utf-8", errors="ignore")

    # --- Inspect incoming request details ---
    print("=== INCOMING DEVICE PUSH ===")
    print("Headers Content-Type:", request.headers.get("content-type"))
    print("Query params:", dict(request.query_params))
    print("Raw body Python type:", type(raw_bytes))  # <class 'bytes'>
    print("Decoded body Python type:", type(body))    # <class 'str'>
    print("Raw payload (repr):", repr(body))          # Shows \t, \r, \n clearly
    print("============================")

    if table == "ATTLOG":
        records = []
        for line in body.strip().splitlines():
            parts = line.split("\t")
            if len(parts) < 4:
                continue
            
            record = {
                "device_sn": SN,
                "pin": parts[0],
                "punched_at": datetime.strptime(parts[1], "%Y-%m-%d %H:%M:%S"),
                "status": int(parts[2]),
                "verify": int(parts[3]),
            }
            records.append(record)

        if records:
            # Print types of the parsed dictionary fields for the first record
            print("Parsed record field types:", {k: type(v).__name__ for k, v in records[0].items()})
            
        print(f"Received {len(records)} attendance records from device {SN}")
        print(records)

    return Response(content="OK", media_type="text/plain")


# @router.get("/getrequest")
# async def get_commands(SN: str = Query(...)):
#     """Device polls for pending commands (add user, reboot...). 'OK' = none."""
#     _check_device(SN)
#     return Response(content="OK", media_type="text/plain")


@router.get("/getrequest")
async def get_commands(SN: str = Query(...)):
    """Device polls for pending commands (add user, reboot...). 'OK' = none."""
    _check_device(SN)

    if SN not in RECOVERED_DEVICES:
        RECOVERED_DEVICES.add(SN)
        commands = (
            "C:101:DATA QUERY USERINFO\n"
            "C:102:DATA QUERY ATTLOG StartTime=2020-01-01 00:00:00\tEndTime=2030-12-31 23:59:59\n"
        )
        return Response(content=commands, media_type="text/plain")

    return Response(content="OK", media_type="text/plain")


@router.post("/devicecmd")
async def command_result(request: Request, SN: str = Query(...)):
    await request.body()
    return Response(content="OK", media_type="text/plain")