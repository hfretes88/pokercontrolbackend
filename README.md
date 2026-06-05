# PokerControl Backend

REST API for [PokerControl](https://github.com/hfretes88/PokerControl) built with **FastAPI** + **MongoDB**.
Replaces the AsyncStorage layer of the mobile app with a persistent, centralized backend.

> Developed with the assistance of [Claude](https://claude.ai) by Anthropic.

---

## Tech Stack

| Layer | Technology |
|---|---|
| Framework | FastAPI 0.115 |
| Runtime | Python 3.12+ |
| Database driver | Motor 3.6 (async MongoDB) |
| Validation | Pydantic v2 |
| Server | Uvicorn |

---

## Project Structure

```
app/
├── main.py              # FastAPI app + lifespan (DB connect/disconnect)
├── config.py            # Settings from .env via pydantic-settings
├── database.py          # Motor client, get_db()
├── models/
│   ├── player.py        # Player, Adjustment Pydantic models
│   └── session.py       # Session, Participant, Buy Pydantic models
├── routers/
│   ├── players.py       # /players — CRUD + adjustments + stats
│   ├── sessions.py      # /sessions — CRUD + participants + buys + results
│   └── ranking.py       # /ranking — global leaderboard
└── services/
    ├── calc.py          # Pure functions: calcParticipant, calcSession, calcDebts
    ├── player_service.py  # Player logic + stats + history
    └── session_service.py # Session logic
```

---

## Setup

### 1. Clone and create virtualenv

```bash
git clone <repo-url>
cd pokercontrolbackend
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure environment

```bash
cp .env.example .env
```

Edit `.env` with your MongoDB connection string:

```env
# Local MongoDB
MONGODB_URL=mongodb://localhost:27017
DATABASE_NAME=pokercontrol

# MongoDB Atlas
# MONGODB_URL=mongodb+srv://<user>:<password>@<cluster>.mongodb.net/?retryWrites=true&w=majority
```

### 4. Run

```bash
uvicorn app.main:app --reload
```

API available at `http://localhost:8000`  
Interactive docs at `http://localhost:8000/docs`

---

## API Endpoints

### Players
| Method | Path | Description |
|---|---|---|
| GET | `/players/` | List all players |
| POST | `/players/` | Create player |
| DELETE | `/players/{id}` | Delete player |
| GET | `/players/{id}/stats` | Full stats (history, balance, win rate) |
| POST | `/players/{id}/adjustments` | Add manual debt/credit |
| DELETE | `/players/{id}/adjustments/{adj_id}` | Delete adjustment |

### Sessions
| Method | Path | Description |
|---|---|---|
| GET | `/sessions/` | List all sessions |
| POST | `/sessions/` | Create empty session |
| POST | `/sessions/with-buys` | Create session with initial buy-ins |
| GET | `/sessions/{id}` | Get session detail |
| PUT | `/sessions/{id}/close` | Close session |
| DELETE | `/sessions/{id}` | Delete session |
| GET | `/sessions/{id}/calc` | Total pot and balance diff |
| GET | `/sessions/{id}/debts` | Minimum-transfer debt settlements |
| POST | `/sessions/{id}/participants` | Add player to session |
| DELETE | `/sessions/{id}/participants/{player_id}` | Remove player |
| POST | `/sessions/{id}/participants/{player_id}/buys` | Register chip buy |
| DELETE | `/sessions/{id}/participants/{player_id}/buys/{index}` | Remove buy |
| PUT | `/sessions/{id}/participants/{player_id}/final-amount` | Set final chip count |

### Ranking
| Method | Path | Description |
|---|---|---|
| GET | `/ranking/` | Global leaderboard sorted by total balance |

---

## MongoDB Collections

| Collection | Description |
|---|---|
| `players` | Players with embedded `adjustments[]` |
| `sessions` | Sessions with embedded `participants[]` → `buys[]` |

No migrations needed — MongoDB is schemaless. Collections are created automatically on first insert.
