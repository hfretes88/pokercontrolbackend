"""
Pure calculation functions — direct port of the logic in storage.js.
No DB access, no side effects.
"""


def calc_participant(participant: dict) -> dict:
    total_bought = sum(b["amount"] for b in participant.get("buys", []))
    final_amount = participant.get("finalAmount") or 0
    return {
        "totalBought": total_bought,
        "finalAmount": final_amount,
        "balance": final_amount - total_bought,
    }


def calc_session(session: dict) -> dict:
    total_pot = sum(
        sum(b["amount"] for b in p.get("buys", []))
        for p in session.get("participants", [])
    )
    total_out = sum(
        p.get("finalAmount") or 0
        for p in session.get("participants", [])
    )
    return {"totalPot": total_pot, "totalOut": total_out, "diff": total_out - total_pot}


def calc_debts(session: dict) -> list[dict]:
    """
    Minimum-transfers debt settlement algorithm.
    Returns list of { from, to, amount }.
    """
    balances = []
    for p in session.get("participants", []):
        if p.get("finalAmount") is None:
            continue
        balance = calc_participant(p)["balance"]
        balances.append({"name": p["name"], "balance": balance})

    if not balances:
        return []

    debtors = [{"name": b["name"], "balance": abs(b["balance"])} for b in balances if b["balance"] < 0]
    creditors = [{"name": b["name"], "balance": b["balance"]} for b in balances if b["balance"] > 0]

    transactions = []
    i, j = 0, 0

    while i < len(debtors) and j < len(creditors):
        amount = min(debtors[i]["balance"], creditors[j]["balance"])
        if amount > 0.5:
            transactions.append({
                "from": debtors[i]["name"],
                "to": creditors[j]["name"],
                "amount": round(amount),
            })
        debtors[i]["balance"] -= amount
        creditors[j]["balance"] -= amount
        if debtors[i]["balance"] < 0.5:
            i += 1
        if creditors[j]["balance"] < 0.5:
            j += 1

    return transactions
