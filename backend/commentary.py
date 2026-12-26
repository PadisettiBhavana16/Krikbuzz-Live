import os
import threading
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv("backend/.env")

api_key = os.getenv("GEMINI_API_KEY")
model_name = "gemini-3.5-flash-lite"

commentary_count = 0
commentary_lock = threading.Lock()

AI_COMMENTARY_EVERY = 90


def generate_ai_response(prompt):

    if not api_key:
        print("Gemini Error: API key missing")
        return None

    try:
        client = genai.Client(
            api_key=api_key,
            http_options=types.HttpOptions(timeout=10000)
        )

        response = client.models.generate_content(
            model=model_name,
            contents=prompt
        )

        return response.text.strip() if response.text else None

    except Exception as e:
        print("Gemini Error:", type(e).__name__)
        print("Error details:", str(e))
        return None


def generate_commentary(runs, wicket=False):

    global commentary_count

    with commentary_lock:
        commentary_count += 1
        use_ai = commentary_count % AI_COMMENTARY_EVERY == 0

    if use_ai:

        prompt = f"""
        You are a professional cricket commentator.

        Runs scored: {runs}
        Wicket: {wicket}

        Generate exciting cricket commentary
        within 20 words.
        Return only commentary.
        """

        answer = generate_ai_response(prompt)

        if answer:
            return answer

    if wicket:
        return "WICKET! The batter is dismissed!"

    if runs == 6:
        return "SIX! What a magnificent shot!"

    if runs == 4:
        return "FOUR! Beautiful boundary!"

    if runs == 0:
        return "Dot ball! Good bowling."

    return f"{runs} run(s) scored."