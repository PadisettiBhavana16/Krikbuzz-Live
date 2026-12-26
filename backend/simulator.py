import asyncio
import random

from backend.database import get_connection
from backend.commentary import generate_commentary
from backend.websocket_manager import manager

running_matches = set()


async def simulate_match(match_id: int):

    if match_id in running_matches:
        return

    running_matches.add(match_id)

    try:
        while True:

            conn = get_connection()

            try:
                match = conn.execute(
                    "SELECT * FROM matches WHERE id = ?",
                    (match_id,)
                ).fetchone()

                if match is None:
                    return

                if match["status"] == "completed":
                    return

                runs = random.choice([0, 1, 2, 3, 4, 6])
                wicket = 1 if random.random() < 0.05 else 0

                if wicket:
                    runs = 0

                ball_number = match["balls"] + 1

                commentary = await asyncio.to_thread(
                    generate_commentary,
                    runs,
                    bool(wicket)
                )

                conn.execute("""
                    INSERT INTO balls
                    (match_id, ball_number, runs, wicket, commentary)
                    VALUES (?, ?, ?, ?, ?)
                """, (
                    match_id,
                    ball_number,
                    runs,
                    wicket,
                    commentary
                ))

                total_runs = match["runs"] + runs
                total_wickets = match["wickets"] + wicket

                conn.execute("""
                    UPDATE matches
                    SET runs = ?,
                        wickets = ?,
                        balls = ?,
                        status = 'live'
                    WHERE id = ?
                """, (
                    total_runs,
                    total_wickets,
                    ball_number,
                    match_id
                ))

                completed = False
                winner = None

                if match["innings"] == 1:

                    if ball_number >= 120 or total_wickets >= 10:

                        conn.execute("""
                            UPDATE matches
                            SET innings = 2,
                                first_innings_runs = ?,
                                first_innings_balls = ?,
                                runs = 0,
                                wickets = 0
                            WHERE id = ?
                        """, (
                            total_runs,
                            ball_number,
                            match_id
                        ))

                else:

                    second_balls = (
                        ball_number - match["first_innings_balls"]
                    )

                    first_runs = match["first_innings_runs"]

                    if (
                        total_runs > first_runs
                        or second_balls >= 120
                        or total_wickets >= 10
                    ):

                        if total_runs > first_runs:
                            winner = match["team_b"]

                        elif total_runs < first_runs:
                            winner = match["team_a"]

                        else:
                            winner = "Tie"

                        conn.execute("""
                            UPDATE matches
                            SET status = 'completed',
                                winner_team = ?
                            WHERE id = ?
                        """, (winner, match_id))

                        if winner != "Tie":

                            conn.execute("""
                                UPDATE predictions
                                SET points = CASE
                                    WHEN predicted_team = ? THEN 10
                                    ELSE 0
                                END
                                WHERE match_id = ?
                            """, (winner, match_id))

                        completed = True

                updated_match = conn.execute(
                    "SELECT * FROM matches WHERE id = ?",
                    (match_id,)
                ).fetchone()

                conn.commit()

                await manager.broadcast(match_id, {
                    "type": "ball_update",
                    "match_id": match_id,
                    "ball_number": ball_number,
                    "runs": runs,
                    "wicket": wicket,
                    "commentary": commentary,
                    "score": updated_match["runs"],
                    "wickets": updated_match["wickets"],
                    "innings": updated_match["innings"],
                    "status": updated_match["status"],
                    "winner": winner
                })

                if completed:
                    return

            finally:
                conn.close()

            await asyncio.sleep(3)

    finally:
        running_matches.discard(match_id)