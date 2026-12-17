"""Register the /api routes."""

from fastapi import APIRouter

from api import health

router = APIRouter(prefix="/api")
for feature in (health,):
    router.include_router(router=feature.router)
