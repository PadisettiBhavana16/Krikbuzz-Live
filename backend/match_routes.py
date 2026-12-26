import asyncio

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from backend.database import get_connection
from backend.auth_routes import get_admin_user
from backend.simulator import simulate_match

router = APIRouter(prefix="/api/matches", tags=["Matches"])


class MatchCreate(BaseModel):
    team_a: str
    team_b: str
    venue: str


@router.post("/")
def create_match(
    match: MatchCreate,
    admin=Depends(get_admin_user)
):
    conn = get_connection()

    try:
        cursor = conn.execute("""
            INSERT INTO matches (team_a, team_b, venue)
            VALUES (?, ?, ?)
        """, (match.team_a, match.team_b, match.venue))

        conn.commit()

        return {
            "message": "Match created successfully",
            "match_id": cursor.lastrowid
        }

    finally:
        conn.close()


@router.get("/")
def get_matches():
    conn = get_connection()

    try:
        matches = conn.execute(
            "SELECT * FROM matches"
        ).fetchall()

        return [dict(match) for match in matches]

    finally:
        conn.close()


@router.get("/{match_id}")
def get_match(match_id: int):
    conn = get_connection()

    try:
        match = conn.execute(
            "SELECT * FROM matches WHERE id = ?",
            (match_id,)
        ).fetchone()

        if match is None:
            raise HTTPException(
                status_code=404,
                detail="Match not found"
            )

        return dict(match)

    finally:
        conn.close()


@router.post("/{match_id}/start")
async def start_match(
    match_id: int,
    admin=Depends(get_admin_user)
):
    conn = get_connection()

    try:
        match = conn.execute(
            "SELECT * FROM matches WHERE id = ?",
            (match_id,)
        ).fetchone()

        if match is None:
            raise HTTPException(
                status_code=404,
                detail="Match not found"
            )

        if match["status"] != "upcoming":
            raise HTTPException(
                status_code=400,
                detail="Match already started or completed"
            )

        conn.execute(
            "UPDATE matches SET status = 'live' WHERE id = ?",
            (match_id,)
        )

        conn.commit()

        asyncio.create_task(simulate_match(match_id))

        return {
            "message": "Match started successfully"
        }

    finally:
        conn.close()