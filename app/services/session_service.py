from datetime import datetime, timezone
from bson import ObjectId
from app.database import get_db
from app.services.calc import calc_session, calc_debts


def _serialize(doc: dict | None) -> dict | None:
    if doc is None:
        return None
    doc["id"] = str(doc.pop("_id"))
    return doc


async def get_sessions() -> list[dict]:
    db = get_db()
    return [_serialize(s) async for s in db.sessions.find().sort("createdAt", -1)]


async def get_session(session_id: str) -> dict | None:
    db = get_db()
    doc = await db.sessions.find_one({"_id": ObjectId(session_id)})
    return _serialize(doc)


async def create_session(name: str) -> dict:
    db = get_db()
    doc = {
        "name": name.strip(),
        "createdAt": datetime.now(timezone.utc),
        "status": "active",
        "participants": [],
    }
    result = await db.sessions.insert_one(doc)
    doc["_id"] = result.inserted_id
    return _serialize(doc)


async def create_session_with_buys(name: str, entries: list[dict]) -> dict:
    db = get_db()
    now = datetime.now(timezone.utc)
    participants = [
        {
            "playerId": e["playerId"],
            "name": e["playerName"],
            "buys": [{"amount": float(e["amount"]), "timestamp": now}],
            "finalAmount": None,
        }
        for e in entries
        if float(e.get("amount", 0)) > 0
    ]
    doc = {
        "name": name.strip(),
        "createdAt": now,
        "status": "active",
        "participants": participants,
    }
    result = await db.sessions.insert_one(doc)
    doc["_id"] = result.inserted_id
    return _serialize(doc)


async def close_session(session_id: str) -> dict | None:
    db = get_db()
    result = await db.sessions.find_one_and_update(
        {"_id": ObjectId(session_id)},
        {"$set": {"status": "closed", "closedAt": datetime.now(timezone.utc)}},
        return_document=True,
    )
    return _serialize(result)


async def delete_session(session_id: str) -> bool:
    db = get_db()
    result = await db.sessions.delete_one({"_id": ObjectId(session_id)})
    return result.deleted_count > 0


async def add_participant(session_id: str, player_id: str, player_name: str) -> dict | None:
    db = get_db()
    session = await db.sessions.find_one({"_id": ObjectId(session_id)})
    if not session:
        return None
    if any(p["playerId"] == player_id for p in session.get("participants", [])):
        return _serialize(session)
    result = await db.sessions.find_one_and_update(
        {"_id": ObjectId(session_id)},
        {"$push": {"participants": {
            "playerId": player_id,
            "name": player_name,
            "buys": [],
            "finalAmount": None,
        }}},
        return_document=True,
    )
    return _serialize(result)


async def remove_participant(session_id: str, player_id: str) -> dict | None:
    db = get_db()
    result = await db.sessions.find_one_and_update(
        {"_id": ObjectId(session_id)},
        {"$pull": {"participants": {"playerId": player_id}}},
        return_document=True,
    )
    return _serialize(result)


async def add_buy(session_id: str, player_id: str, amount: float) -> dict | None:
    db = get_db()
    buy = {"amount": amount, "timestamp": datetime.now(timezone.utc)}
    result = await db.sessions.find_one_and_update(
        {"_id": ObjectId(session_id), "participants.playerId": player_id},
        {"$push": {"participants.$.buys": buy}},
        return_document=True,
    )
    return _serialize(result)


async def remove_buy(session_id: str, player_id: str, buy_index: int) -> dict | None:
    db = get_db()
    session = await db.sessions.find_one({"_id": ObjectId(session_id)})
    if not session:
        return None
    participant = next((p for p in session["participants"] if p["playerId"] == player_id), None)
    if not participant or buy_index >= len(participant["buys"]):
        return None
    participant["buys"].pop(buy_index)
    await db.sessions.update_one(
        {"_id": ObjectId(session_id), "participants.playerId": player_id},
        {"$set": {"participants.$.buys": participant["buys"]}},
    )
    return _serialize(await db.sessions.find_one({"_id": ObjectId(session_id)}))


async def set_final_amount(session_id: str, player_id: str, amount: float) -> dict | None:
    db = get_db()
    result = await db.sessions.find_one_and_update(
        {"_id": ObjectId(session_id), "participants.playerId": player_id},
        {"$set": {"participants.$.finalAmount": amount}},
        return_document=True,
    )
    return _serialize(result)


async def get_session_calc(session_id: str) -> dict | None:
    session = await get_session(session_id)
    return calc_session(session) if session else None


async def get_session_debts(session_id: str) -> list | None:
    session = await get_session(session_id)
    return calc_debts(session) if session else None
