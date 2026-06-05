from fastapi import APIRouter
from app.services import player_service

router = APIRouter(prefix="/ranking", tags=["ranking"])


@router.get("/")
async def get_ranking():
    return await player_service.get_global_ranking()
