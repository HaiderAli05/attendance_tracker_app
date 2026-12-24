from typing import Annotated

from fastapi import APIRouter, Depends, Query, Request
from fastapi.responses import PlainTextResponse

from src.app.core.database import DbSession
from src.app.core.security import require_device_network
from src.app.modules.iclock import service


Serial = Annotated[str, Query(alias="SN", pattern=r"^[A-Za-z0-9]{1,32}$")]

async def check_device_address(request: Request, serial: Serial, db: DbSession) -> None:
    await service.check_address(db, serial, request.client.host)


router = APIRouter(prefix="/iclock", tags=["ZKTeco Device"],
                   dependencies=[Depends(require_device_network),
                                 Depends(check_device_address)])


@router.get("/cdata", response_class=PlainTextResponse)
async def handshake(serial: Serial, db: DbSession):
    reply = await service.handshake(db, serial)
    await db.commit()
    return reply


@router.post("/cdata", response_class=PlainTextResponse)
async def receive(request: Request, serial: Serial, db: DbSession,
                  table: str = Query("", max_length=20),
                  stamp: str = Query("", alias="Stamp", pattern=r"^\d{0,32}$"),
                  op_stamp: str = Query("", alias="OpStamp", pattern=r"^\d{0,32}$")):
    raw = await request.body()
    body = raw.decode("utf-8", errors="replace").replace("\x00", "")
    count = await service.receive(db, serial, table.upper(), stamp or op_stamp, body)
    await db.commit()  # reply OK only after the data is saved
    return f"OK: {count}"


@router.get("/getrequest", response_class=PlainTextResponse)
async def get_commands(serial: Serial, db: DbSession):
    reply = await service.poll(db, serial)
    await db.commit()
    return reply


@router.post("/devicecmd", response_class=PlainTextResponse)
async def command_result(request: Request, serial: Serial, db: DbSession):
    body = (await request.body()).decode("utf-8", errors="replace")
    await service.results(db, serial, body)
    await db.commit()
    return "OK"

@router.get("/ping", response_class=PlainTextResponse)
async def ping(serial: Serial, db: DbSession):
    await service.ping(db, serial)
    await db.commit()
    return "OK"