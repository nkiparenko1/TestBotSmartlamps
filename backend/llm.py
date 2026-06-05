"""DeepSeek API client."""
import httpx

from backend.config import DEEPSEEK_API_KEY, DEEPSEEK_API_URL, DEEPSEEK_MODEL


class DeepSeekError(Exception):
    """Raised when DeepSeek API call fails."""


async def chat_completion(messages: list[dict[str, str]]) -> str:
    """Send chat completion request to DeepSeek."""
    if not DEEPSEEK_API_KEY:
        raise DeepSeekError("DEEPSEEK_API_KEY не задан. Добавьте ключ в файл .env")

    headers = {
        "Authorization": f"Bearer {DEEPSEEK_API_KEY}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": DEEPSEEK_MODEL,
        "messages": messages,
        "temperature": 0.7,
        "max_tokens": 1500,
    }

    try:
        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.post(DEEPSEEK_API_URL, headers=headers, json=payload)
    except httpx.TimeoutException as exc:
        raise DeepSeekError("Превышено время ожидания ответа от DeepSeek") from exc
    except httpx.RequestError as exc:
        raise DeepSeekError(f"Ошибка сети: {exc}") from exc

    if response.status_code == 401:
        raise DeepSeekError("Неверный API-ключ DeepSeek")
    if response.status_code == 429:
        raise DeepSeekError("Превышен лимит запросов DeepSeek. Попробуйте позже.")
    if response.status_code >= 400:
        raise DeepSeekError(f"Ошибка DeepSeek API: {response.status_code}")

    data = response.json()
    try:
        return data["choices"][0]["message"]["content"].strip()
    except (KeyError, IndexError, TypeError) as exc:
        raise DeepSeekError("Неожиданный формат ответа DeepSeek") from exc
