from pydantic import BaseModel
from typing import List
from datetime import datetime


class AdjustmentCreate(BaseModel):
    description: str = ""
    amount: float


class Adjustment(BaseModel):
    id: str
    description: str
    amount: float
    date: datetime


class PlayerCreate(BaseModel):
    name: str


class Player(BaseModel):
    id: str
    name: str
    createdAt: datetime
    adjustments: List[Adjustment] = []
