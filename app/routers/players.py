from fastapi import APIRouter, HTTPException, status
from app.models.player import PlayerCreate, AdjustmentCreate
from app.services import player_service

router = APIRouter(prefix="/players", tags=["players"])


@router.get("/")
async def list_players():
    return await player_service.get_players()


@router.post("/", status_code=status.HTTP_201_CREATED)
async def create_player(body: PlayerCreate):
    return await player_service.create_player(body.name)


@router.delete("/{player_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_player(player_id: str):
    if not await player_service.delete_player(player_id):
        raise HTTPException(status_code=404, detail="Player not found")


@router.get("/{player_id}/stats")
async def get_player_stats(player_id: str):
    stats = await player_service.get_player_stats(player_id)
    if not stats:
        raise HTTPException(status_code=404, detail="No stats available for this player")
    return stats


@router.post("/{player_id}/adjustments", status_code=status.HTTP_201_CREATED)
async def add_adjustment(player_id: str, body: AdjustmentCreate):
    result = await player_service.add_adjustment(player_id, body.description, body.amount)
    if not result:
        raise HTTPException(status_code=404, detail="Player not found")
    return result


@router.delete("/{player_id}/adjustments/{adjustment_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_adjustment(player_id: str, adjustment_id: str):
    if not await player_service.delete_adjustment(player_id, adjustment_id):
        raise HTTPException(status_code=404, detail="Player or adjustment not found")
