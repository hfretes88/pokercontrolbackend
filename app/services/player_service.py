from datetime import datetime, timezone
from bson import ObjectId
from app.database import get_db
from app.services.calc import calc_participant


def _serialize(doc: dict | None) -> dict | None:
    if doc is None:
        return None
    doc["id"] = str(doc.pop("_id"))
    return doc


async def get_players() -> list[dict]:
    db = get_db()
    return [_serialize(p) async for p in db.players.find()]


async def create_player(name: str) -> dict:
    db = get_db()
    doc = {
        "name": name.strip(),
        "createdAt": datetime.now(timezone.utc),
        "adjustments": [],
    }
    result = await db.players.insert_one(doc)
    doc["_id"] = result.inserted_id
    return _serialize(doc)


async def delete_player(player_id: str) -> bool:
    db = get_db()
    result = await db.players.delete_one({"_id": ObjectId(player_id)})
    return result.deleted_count > 0


async def add_adjustment(player_id: str, description: str, amount: float) -> dict | None:
    db = get_db()
    adjustment = {
        "id": str(ObjectId()),
        "description": description.strip() or ("Deuda previa" if amount < 0 else "Cobro previo"),
        "amount": amount,
        "date": datetime.now(timezone.utc),
    }
    result = await db.players.find_one_and_update(
        {"_id": ObjectId(player_id)},
        {"$push": {"adjustments": adjustment}},
        return_document=True,
    )
    return _serialize(result)


async def delete_adjustment(player_id: str, adjustment_id: str) -> dict | None:
    db = get_db()
    result = await db.players.find_one_and_update(
        {"_id": ObjectId(player_id)},
        {"$pull": {"adjustments": {"id": adjustment_id}}},
        return_document=True,
    )
    return _serialize(result)


async def get_player_history(player_id: str) -> list[dict]:
    db = get_db()
    history = []
    async for session in db.sessions.find({"status": "closed"}):
        participant = next(
            (
                p for p in session.get("participants", [])
                if p["playerId"] == player_id and p.get("finalAmount") is not None
            ),
            None,
        )
        if not participant:
            continue
        calc = calc_participant(participant)
        history.append({
            "sessionId": str(session["_id"]),
            "sessionName": session["name"],
            "date": session.get("closedAt") or session["createdAt"],
            "totalBought": calc["totalBought"],
            "finalAmount": calc["finalAmount"],
            "balance": calc["balance"],
        })
    history.sort(key=lambda h: h["date"], reverse=True)
    return history


async def get_player_stats(player_id: str) -> dict | None:
    history = await get_player_history(player_id)

    db = get_db()
    player = await db.players.find_one({"_id": ObjectId(player_id)})
    if not player:
        return None

    adjustments = sorted(
        player.get("adjustments", []),
        key=lambda a: a["date"],
        reverse=True,
    )
    adjustments_total = sum(a["amount"] for a in adjustments)

    if not history and not adjustments:
        return None

    wins = sum(1 for h in history if h["balance"] > 0)
    losses = sum(1 for h in history if h["balance"] < 0)
    ties = sum(1 for h in history if h["balance"] == 0)
    session_balance = sum(h["balance"] for h in history)

    best_game = max(history, key=lambda h: h["balance"]) if history else None
    worst_game = min(history, key=lambda h: h["balance"]) if history else None

    return {
        "totalGames": len(history),
        "wins": wins,
        "losses": losses,
        "ties": ties,
        "winRate": round((wins / len(history)) * 100) if history else 0,
        "totalBalance": session_balance + adjustments_total,
        "sessionBalance": session_balance,
        "adjustmentsTotal": adjustments_total,
        "adjustments": adjustments,
        "bestGame": best_game,
        "worstGame": worst_game,
        "history": history,
    }


async def get_global_ranking() -> list[dict]:
    players = await get_players()
    ranking = []
    for p in players:
        stats = await get_player_stats(p["id"])
        if stats:
            ranking.append({"playerId": p["id"], "name": p["name"], **stats})
    ranking.sort(key=lambda r: (-r["totalBalance"], -r["totalGames"]))
    return ranking
