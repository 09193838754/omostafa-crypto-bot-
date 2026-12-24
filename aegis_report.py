import os
import sys
from datetime import datetime, timezone

import requests

TIMEOUT = (5, 15)


def required_env(name):
    value = os.getenv(name)
    if not value:
        raise RuntimeError(f"Missing required GitHub Actions secret: {name}")
    return value


def build_report():
    endpoint = required_env("AEGIS_REPORT_URL")
    token = required_env("AEGIS_REPORT_TOKEN")
    response = requests.get(
        endpoint,
        headers={"Authorization": f"Bearer {token}", "Accept": "application/json"},
        timeout=TIMEOUT,
    )
    response.raise_for_status()
    payload = response.json()
    message = payload.get("text") if isinstance(payload, dict) else None
    if not isinstance(message, str) or not message.strip():
        raise RuntimeError("AEGIS reporting endpoint returned no report text")
    if len(message) > 4000:
        raise RuntimeError("AEGIS report exceeds Telegram's safe message length")
    return message


def send_telegram(message):
    token = required_env("TELEGRAM_TOKEN")
    chat_id = required_env("TELEGRAM_CHAT_ID")
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    response = requests.post(
        url,
        json={"chat_id": chat_id, "text": message, "disable_web_page_preview": True},
        timeout=TIMEOUT,
    )
    response.raise_for_status()
    payload = response.json()
    if not payload.get("ok"):
        raise RuntimeError("Telegram rejected the report")


if __name__ == "__main__":
    try:
        send_telegram(build_report())
        print("AEGIS report sent to Telegram.")
    except Exception as exc:
        # Never print tokens, request URLs, or response bodies.
        print(f"AEGIS Telegram report failed: {type(exc).__name__}", file=sys.stderr)
        raise
