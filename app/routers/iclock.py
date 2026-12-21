# app/routers/iclock.py
from datetime import datetime
from fastapi import APIRouter, Request, Response, Query, HTTPException
from app.core.config import settings

router = APIRouter(prefix="/iclock", tags=["ZKTeco Device"])

ALLOWED_SERIALS = settings.ALLOWED_SERIALS


def _check_device(sn: str):
    if sn not in ALLOWED_SERIALS:
        raise HTTPException(status_code=403, detail="Unknown device")


@router.get("/cdata")
async def handshake(SN: str = Query(...)):
    """Device calls this on boot to ask for server config."""
    _check_device(SN)
    config = (
        f"GET OPTION FROM: {SN}\n"
        "ErrorDelay=60\n"
        "Delay=30\n"
        "TransTimes=00:00;14:00\n"
        "TransInterval=1\n"
        "TransFlag=TransData AttLog OpLog\n"
        "Realtime=1\n"
        "Encrypt=0\n"
    )
    return Response(content=config, media_type="text/plain")


@router.post("/cdata")
async def receive_data(request: Request, SN: str = Query(...), table: str = Query("")):
    """Device pushes attendance logs (table=ATTLOG) here."""
    _check_device(SN)
    body = (await request.body()).decode("utf-8", errors="ignore")

    if table == "ATTLOG":
        records = []
        for line in body.strip().splitlines():
            # PIN \t Timestamp \t Status \t Verify \t Workcode ...
            parts = line.split("\t")
            if len(parts) < 4:
                continue
            records.append({
                "device_sn": SN,
                "pin": parts[0],
                "punched_at": datetime.strptime(parts[1], "%Y-%m-%d %H:%M:%S"),
                "status": int(parts[2]),   # check-in / check-out code
                "verify": int(parts[3]),   # fingerprint / face / card
            })
        # TODO: bulk insert with ON CONFLICT DO NOTHING
        # await save_punches(records)
        print(f"Received {len(records)} attendance records from device {SN}")
        print(records)

    # The device expects this exact reply or it will resend
    return Response(content="OK", media_type="text/plain")


@router.get("/getrequest")
async def get_commands(SN: str = Query(...)):
    """Device polls for pending commands (add user, reboot...). 'OK' = none."""
    _check_device(SN)
    return Response(content="OK", media_type="text/plain")


@router.post("/devicecmd")
async def command_result(request: Request, SN: str = Query(...)):
    await request.body()
    return Response(content="OK", media_type="text/plain")