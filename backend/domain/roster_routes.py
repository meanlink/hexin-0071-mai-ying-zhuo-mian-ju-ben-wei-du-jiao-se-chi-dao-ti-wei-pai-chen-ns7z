from fastapi import APIRouter, Depends

from core.access import allow
from core.db import transaction
from domain import roster
from domain.contracts import ArrivalIn

router=APIRouter(prefix="/tables",tags=["Anonymous reading room"])


@router.get("/{code}")
def detail(code: str,_=Depends(allow())):
    with transaction() as conn:
        return roster.detail(conn,code)


@router.post("/{code}/readers/{alias}/arrive")
def check_in(code: str,alias: str,body: ArrivalIn,_=Depends(allow("operator"))):
    with transaction() as conn:
        return roster.arrival(conn,code,alias,body.minute)
