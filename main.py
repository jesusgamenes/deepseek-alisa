import os
from fastapi import FastAPI, Request
import requests

app = FastAPI()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")


@app.get("/")
async def health():
    return {"status": "ok"}


@app.post("/")
async def main(request: Request):
    body = await request.json()
    user_text = body["request"]["original_utterance"]

    if not user_text:
        return {
            "version": body["version"],
            "session": body["session"],
            "response": {
                "end_session": False,
                "text": "Привет! Спроси меня о чём-нибудь."
            }
        }

    if not GEMINI_API_KEY:
        return {
            "version": body["version"],
            "session": body["session"],
            "response": {
                "end_session": False,
                "text": "Ошибка: API-ключ Gemini не настроен."
            }
        }

    url = (
        f"https://generativelanguage.googleapis.com/v1beta/models/"
        f"{GEMINI_MODEL}:generateContent?key={GEMINI_API_KEY}"
    )

    try:
        response = requests.post(
            url,
            headers={"Content-Type": "application/json"},
            json={
                "contents": [
                    {"parts": [{"text": user_text}]}
                ]
            },
            timeout=30
        )
        print("STATUS:", response.status_code)
        print("BODY:", response.text[:500])

        if response.status_code != 200:
            answer = f"Ошибка Gemini (код {response.status_code}). Проверьте ключ и регион."
        else:
            data = response.json()
            candidates = data.get("candidates")
            if not candidates:
                answer = "Gemini вернул пустой ответ. Попробуйте ещё раз."
            else:
                answer = candidates[0]["content"]["parts"][0]["text"]
    except Exception as e:
        print(f"Исключение при запросе к Gemini: {e}")
        answer = "Извините, произошла ошибка при обращении к модели."

    return {
        "version": body["version"],
        "session": body["session"],
        "response": {
            "end_session": False,
            "text": answer
        }
    }
