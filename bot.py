import os
import requests

TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")
TICKER_URL = "https://api.albank.exchange/v1/market/ticker?symbol=BTCUSDT"
TIMEOUT = (5, 10)


def send_telegram(message):
    if not TELEGRAM_TOKEN or not CHAT_ID:
        raise RuntimeError("TELEGRAM_TOKEN or TELEGRAM_CHAT_ID is not configured")

    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    response = requests.post(
        url,
        json={"chat_id": CHAT_ID, "text": message},
        timeout=TIMEOUT,
    )
    response.raise_for_status()
    payload = response.json()
    if not payload.get("ok"):
        raise RuntimeError("Telegram rejected the message")


def get_price():
    response = requests.get(TICKER_URL, timeout=TIMEOUT)
    response.raise_for_status()
    payload = response.json()

    if isinstance(payload.get("result"), dict) and payload["result"].get("price") is not None:
        return float(payload["result"]["price"])
    if payload.get("price") is not None:
        return float(payload["price"])
    raise RuntimeError("Ticker response did not contain a price")


def main():
    price = get_price()
    send_telegram(f"📊 قیمت BTC/USDT: {price:,.2f}")


if __name__ == "__main__":
    main()
