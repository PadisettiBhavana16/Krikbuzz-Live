from fastapi import APIRouter, HTTPException
from backend.database import get_connection

router = APIRouter(prefix="/api/matches", tags=["Balls"])


@router.get("/{match_id}/balls")
def get_balls(match_id: int):
    conn = get_connection()

    try:
        match = conn.execute(
            "SELECT id FROM matches WHERE id = ?",
            (match_id,)
        ).fetchone()

        if match is None:
            raise HTTPException(
                status_code=404,
                detail="Match not found"
            )

        balls = conn.execute("""
            SELECT * FROM balls
            WHERE match_id = ?
            ORDER BY ball_number DESC
        """, (match_id,)).fetchall()

        return [dict(ball) for ball in balls]

    finally:
        conn.close()