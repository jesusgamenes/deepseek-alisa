import os
from fastapi import FastAPI, Request
import requests

app = FastAPI()

DEEPSEEK_API_URL = "https://api.deepseek.com/v1/chat/completions"
DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY")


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

    try:
        response = requests.post(
            DEEPSEEK_API_URL,
            headers={"Authorization": f"Bearer {DEEPSEEK_API_KEY}"},
            json={
                "model": "deepseek-chat",
                "messages": [{"role": "user", "content": user_text}],
            },
            timeout=30
        )
        print("STATUS:", response.status_code)
        print("BODY:", response.text[:500])

        if response.status_code != 200:
            answer = f"Ошибка DeepSeek (код {response.status_code}). Проверьте API-ключ и баланс."
        else:
            data = response.json()
            choices = data.get("choices")
            if not choices:
                answer = "DeepSeek вернул пустой ответ. Попробуйте ещё раз."
            else:
                answer = choices[0]["message"]["content"]
    except Exception as e:
        print(f"Исключение при запросе к DeepSeek: {e}")
        answer = "Извините, произошла ошибка при обращении к модели."

    return {
        "version": body["version"],
        "session": body["session"],
        "response": {
            "end_session": False,
            "text": answer
        }
    }
