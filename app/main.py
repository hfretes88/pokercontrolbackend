from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.database import connect_db, close_db
from app.routers import players, sessions, ranking


@asynccontextmanager
async def lifespan(app: FastAPI):
    await connect_db()
    yield
    await close_db()


app = FastAPI(
    title="PokerControl API",
    description="Backend for PokerControl — manage poker sessions, players, stats and debt settlements.",
    version="1.0.0",
    lifespan=lifespan,
)

app.include_router(players.router)
app.include_router(sessions.router)
app.include_router(ranking.router)


@app.get("/", tags=["health"])
async def root():
    return {"status": "ok", "service": "PokerControl API v1.0.0"}
