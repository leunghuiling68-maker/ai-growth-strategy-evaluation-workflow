import json
import urllib.request
import urllib.error


DEEPSEEK_BASE_URL = "https://api.deepseek.com/chat/completions"
DEFAULT_MODEL = "deepseek-chat"


class DeepSeekAPIError(Exception):
    pass


def chat_completion(api_key, messages, model=DEFAULT_MODEL, temperature=0.7, timeout=60):
    if not api_key:
        raise DeepSeekAPIError("DEEPSEEK_API_KEY is not set.")

    payload = {
        "model": model,
        "messages": messages,
        "temperature": temperature,
    }

    request = urllib.request.Request(
        DEEPSEEK_BASE_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
        },
        method="POST",
    )

    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            result = json.loads(response.read().decode("utf-8"))
            return result["choices"][0]["message"]["content"]

    except Exception as exc:
        raise DeepSeekAPIError(
            f"DeepSeek request failed: {exc}"
        ) from exc