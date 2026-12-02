from fastapi import APIRouter

from domain import roster_routes, watch_routes

router=APIRouter()
router.include_router(roster_routes.router)
router.include_router(watch_routes.router)
