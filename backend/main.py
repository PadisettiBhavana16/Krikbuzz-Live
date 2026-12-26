import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.database import init_db, get_connection
from backend.auth_routes import router as auth_router
from backend.match_routes import router as match_router
from backend.ball_routes import router as ball_router
from backend.prediction_routes import router as prediction_router
from backend.chat_routes import router as chat_router
from backend.ask_routes import router as ask_router
from backend.websocket_routes import router as websocket_router
from backend.simulator import simulate_match


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()

    conn = get_connection()

    matches = conn.execute(
        "SELECT id FROM matches WHERE status = 'live'"
    ).fetchall()

    conn.close()

    tasks = []

    for match in matches:
        task = asyncio.create_task(
            simulate_match(match["id"])
        )
        tasks.append(task)

    yield

    for task in tasks:
        task.cancel()

    await asyncio.gather(*tasks, return_exceptions=True)


app = FastAPI(
    title="Krikbuzz Live",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "https://krikbuzz-live-ruby-theta.vercel.app"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(match_router)
app.include_router(ball_router)
app.include_router(prediction_router)
app.include_router(chat_router)
app.include_router(ask_router)
app.include_router(websocket_router)


@app.get("/api/health")
def health():
    return {"status": "ok"}