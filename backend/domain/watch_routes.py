from fastapi import APIRouter, Depends

from core.access import allow
from core.db import transaction
from domain import continuation, intake, lines, watch_store
from domain.contracts import ActivateIn, HandoffIn, WatchIn

router=APIRouter(prefix="/watches",tags=["Late reads and substitute line custody"])


@router.post("",status_code=202)
def open_watch(body: WatchIn,user=Depends(allow("operator"))):
    with transaction() as conn:
        return intake.open_watch(conn,body,user["id"])


@router.get("/{item}")
def detail(item: int,_=Depends(allow())):
    with transaction() as conn:
        return watch_store.detail(conn,item)


@router.post("/{item}/activate")
def activate(item: int,body: ActivateIn,_=Depends(allow("admin"))):
    with transaction() as conn:
        return lines.activate(conn,item,body.reader)


@router.post("/{item}/handoff")
def handoff(item: int,body: HandoffIn,user=Depends(allow("operator"))):
    with transaction() as conn:
        return continuation.handoff(conn,item,body.cue_line,user["id"])
