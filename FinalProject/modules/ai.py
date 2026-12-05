import os
import random
import re


def simulate_match_score(team1, team2):
    api_key = os.getenv("GEMINI_API_KEY", "").strip()

    if api_key:
        try:
            from google import genai

            client = genai.Client(api_key=api_key)
            prompt = (
                f"Сгенерируй реалистичный финальный футбольный счёт матча "
                f"{team1} против {team2}. Ответь ТОЛЬКО двумя числами через двоеточие, "
                f"например 2:1. Без лишнего текста."
            )
            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=prompt,
            )
            text = (response.text or "").strip()
            match = re.search(r"(\d+)\s*:\s*(\d+)", text)
            if match:
                return int(match.group(1)), int(match.group(2)), "Gemini AI"
        except Exception:
            pass

    goals1 = random.choices([0, 1, 2, 3, 4], weights=[22, 34, 26, 12, 6])[0]
    goals2 = random.choices([0, 1, 2, 3, 4], weights=[25, 34, 24, 11, 6])[0]
    return goals1, goals2, "AI Simulator (Offline)"


def check_bet_outcome(pick, goals1, goals2):
    if pick == "П1":
        return goals1 > goals2
    elif pick == "X":
        return goals1 == goals2
    elif pick == "П2":
        return goals2 > goals1
    return False