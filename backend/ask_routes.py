import json

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from backend.database import get_connection
from backend.auth_routes import get_current_user
from backend.commentary import generate_ai_response

router = APIRouter(prefix="/api/ask", tags=["Ask the Match"])


class AskRequest(BaseModel):
    match_id: int
    question: str = Field(min_length=1, max_length=500)


@router.post("/")
def ask_match(data: AskRequest, user=Depends(get_current_user)):

    question = data.question.strip()

    if not question:
        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty"
        )

    conn = get_connection()

    match = conn.execute(
        "SELECT * FROM matches WHERE id = ?",
        (data.match_id,)
    ).fetchone()

    conn.close()

    if not match:
        raise HTTPException(
            status_code=404,
            detail="Match not found"
        )

    match_data = dict(match)

    prompt = f"""
    You are a cricket match assistant.

    Match data:
    {json.dumps(match_data)}

    User question:
    {question}

    Answer using only the provided match data.
    In the second innings, runs and wickets
    represent the chasing team's score.
    Team A bats first and Team B chases.
    If the match is completed, use winner_team.
    If information is unavailable, say so.
    Keep the answer short and clear.
    """

    answer = generate_ai_response(prompt)

    if not answer:
        answer = (
            "Gemini AI is currently unavailable. "
            "Please try again."
        )

    return {
        "match_id": data.match_id,
        "question": question,
        "answer": answer
    }