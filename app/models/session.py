from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class Buy(BaseModel):
    amount: float
    timestamp: datetime


class Participant(BaseModel):
    playerId: str
    name: str
    buys: List[Buy] = []
    finalAmount: Optional[float] = None


class SessionCreate(BaseModel):
    name: str


class SessionEntry(BaseModel):
    playerId: str
    playerName: str
    amount: float


class SessionCreateWithBuys(BaseModel):
    name: str
    entries: List[SessionEntry]


class Session(BaseModel):
    id: str
    name: str
    createdAt: datetime
    closedAt: Optional[datetime] = None
    status: str
    participants: List[Participant] = []
