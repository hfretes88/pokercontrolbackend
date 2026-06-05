from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel
from app.models.session import SessionCreate, SessionCreateWithBuys
from app.services import session_service

router = APIRouter(prefix="/sessions", tags=["sessions"])


class ParticipantAdd(BaseModel):
    playerId: str
    playerName: str


class BuyAdd(BaseModel):
    amount: float


class FinalAmountSet(BaseModel):
    amount: float


@router.get("/")
async def list_sessions():
    return await session_service.get_sessions()


@router.post("/", status_code=status.HTTP_201_CREATED)
async def create_session(body: SessionCreate):
    return await session_service.create_session(body.name)


@router.post("/with-buys", status_code=status.HTTP_201_CREATED)
async def create_session_with_buys(body: SessionCreateWithBuys):
    entries = [e.model_dump() for e in body.entries]
    return await session_service.create_session_with_buys(body.name, entries)


@router.get("/{session_id}")
async def get_session(session_id: str):
    session = await session_service.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    return session


@router.put("/{session_id}/close")
async def close_session(session_id: str):
    session = await session_service.close_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    return session


@router.delete("/{session_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_session(session_id: str):
    if not await session_service.delete_session(session_id):
        raise HTTPException(status_code=404, detail="Session not found")


@router.get("/{session_id}/calc")
async def session_calc(session_id: str):
    result = await session_service.get_session_calc(session_id)
    if result is None:
        raise HTTPException(status_code=404, detail="Session not found")
    return result


@router.get("/{session_id}/debts")
async def session_debts(session_id: str):
    result = await session_service.get_session_debts(session_id)
    if result is None:
        raise HTTPException(status_code=404, detail="Session not found")
    return result


@router.post("/{session_id}/participants", status_code=status.HTTP_201_CREATED)
async def add_participant(session_id: str, body: ParticipantAdd):
    result = await session_service.add_participant(session_id, body.playerId, body.playerName)
    if not result:
        raise HTTPException(status_code=404, detail="Session not found")
    return result


@router.delete("/{session_id}/participants/{player_id}")
async def remove_participant(session_id: str, player_id: str):
    result = await session_service.remove_participant(session_id, player_id)
    if not result:
        raise HTTPException(status_code=404, detail="Session not found")
    return result


@router.post("/{session_id}/participants/{player_id}/buys", status_code=status.HTTP_201_CREATED)
async def add_buy(session_id: str, player_id: str, body: BuyAdd):
    result = await session_service.add_buy(session_id, player_id, body.amount)
    if not result:
        raise HTTPException(status_code=404, detail="Session or participant not found")
    return result


@router.delete("/{session_id}/participants/{player_id}/buys/{buy_index}")
async def remove_buy(session_id: str, player_id: str, buy_index: int):
    result = await session_service.remove_buy(session_id, player_id, buy_index)
    if not result:
        raise HTTPException(status_code=404, detail="Session, participant or buy not found")
    return result


@router.put("/{session_id}/participants/{player_id}/final-amount")
async def set_final_amount(session_id: str, player_id: str, body: FinalAmountSet):
    result = await session_service.set_final_amount(session_id, player_id, body.amount)
    if not result:
        raise HTTPException(status_code=404, detail="Session or participant not found")
    return result
