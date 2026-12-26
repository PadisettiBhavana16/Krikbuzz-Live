import sqlite3

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from backend.database import get_connection
from backend.auth_routes import get_current_user

router = APIRouter(
    prefix="/api/predictions",
    tags=["Predictions"]
)


class PredictionRequest(BaseModel):
    match_id: int
    predicted_team: str


@router.post("/")
def submit_prediction(
    prediction: PredictionRequest,
    current_user: dict = Depends(get_current_user)
):
    conn = get_connection()

    try:
        match = conn.execute(
            "SELECT * FROM matches WHERE id = ?",
            (prediction.match_id,)
        ).fetchone()

        if match is None:
            raise HTTPException(
                status_code=404,
                detail="Match not found"
            )

        if match["status"] != "upcoming":
            raise HTTPException(
                status_code=400,
                detail="Prediction closed"
            )

        if prediction.predicted_team not in [
            match["team_a"], match["team_b"]
        ]:
            raise HTTPException(
                status_code=400,
                detail="Invalid team"
            )

        conn.execute("""
            INSERT INTO predictions
            (user_id, match_id, predicted_team)
            VALUES (?, ?, ?)
        """, (
            current_user["id"],
            prediction.match_id,
            prediction.predicted_team
        ))

        conn.commit()

        return {
            "message": "Prediction submitted successfully"
        }

    except sqlite3.IntegrityError:
        conn.rollback()
        raise HTTPException(
            status_code=400,
            detail="Prediction already submitted"
        )

    finally:
        conn.close()


@router.get("/me")
def get_my_predictions(
    current_user: dict = Depends(get_current_user)
):
    conn = get_connection()

    try:
        predictions = conn.execute("""
            SELECT * FROM predictions
            WHERE user_id = ?
        """, (current_user["id"],)).fetchall()

        return [dict(p) for p in predictions]

    finally:
        conn.close()


@router.get("/leaderboard")
def get_leaderboard():
    conn = get_connection()

    try:
        rows = conn.execute("""
            SELECT
                u.id,
                u.email,
                COALESCE(SUM(p.points), 0) AS total_points
            FROM users u
            JOIN predictions p ON u.id = p.user_id
            GROUP BY u.id, u.email
            ORDER BY total_points DESC
        """).fetchall()

        return [dict(row) for row in rows]

    finally:
        conn.close()