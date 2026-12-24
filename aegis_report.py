import os
import sys
from datetime import datetime, timezone

import requests

TIMEOUT = (5, 15)
CHAINS = ("ethereum", "bsc", "base", "arbitrum", "polygon", "optimism", "solana")


def required_env(name):
    value = os.getenv(name)
    if not value:
        raise RuntimeError(f"Missing required GitHub Actions secret: {name}")
    return value


BASE_URL = required_env("AEGIS_SUPABASE_URL").rstrip("/")
SERVICE_KEY = required_env("AEGIS_SUPABASE_SERVICE_ROLE_KEY")
TELEGRAM_TOKEN = required_env("TELEGRAM_TOKEN")
TELEGRAM_CHAT_ID = required_env("TELEGRAM_CHAT_ID")

HEADERS = {
    "apikey": SERVICE_KEY,
    "Authorization": f"Bearer {SERVICE_KEY}",
    "Prefer": "count=exact",
}


def rest_url(table):
    return f"{BASE_URL}/rest/v1/{table}"


def exact_count(table, filters=None, select_column="id"):
    params = {"select": select_column}
    params.update(filters or {})
    headers = dict(HEADERS)
    headers["Range"] = "0-0"
    response = requests.head(rest_url(table), params=params, headers=headers, timeout=TIMEOUT)
    response.raise_for_status()
    content_range = response.headers.get("Content-Range", "")
    if "/" not in content_range:
        raise RuntimeError(f"Count unavailable for {table}")
    total = content_range.rsplit("/", 1)[1]
    if total == "*":
        raise RuntimeError(f"Exact count unavailable for {table}")
    return int(total)


def fetch_rows(table, params):
    response = requests.get(rest_url(table), params=params, headers=HEADERS, timeout=TIMEOUT)
    response.raise_for_status()
    return response.json()


def fmt_time(value):
    if not value:
        return "نداریم"
    return value.replace("T", " ").replace("+00:00", " UTC").replace("Z", " UTC")


def build_report():
    transfer_filter = {"event_type": "eq.transfer"}
    total_transfers = exact_count("aegis_onchain_events", transfer_filter)
    no_usd = exact_count("aegis_onchain_events", {
        **transfer_filter, "amount_usd": "is.null"
    })
    no_direction = exact_count("aegis_onchain_events", {
        **transfer_filter, "direction": "is.null"
    })
    no_dex = exact_count("aegis_onchain_events", {
        **transfer_filter, "dex": "is.null"
    })

    wallet_total = exact_count("aegis_wallet_scores", select_column="chain_key")
    wallet_with_swaps = exact_count("aegis_wallet_scores", {"total_swaps": "gt.0"}, select_column="chain_key")
    wallet_with_profit_records = exact_count(
        "aegis_wallet_scores", {"profitable_swaps": "gt.0"}, select_column="chain_key"
    )
    hunter_signals = exact_count("aegis_hunter_signals")

    registry = fetch_rows(
        "aegis_chain_registry",
        {
            "select": "chain_key,display_name,enabled,coverage_status,last_event_at",
            "chain_key": "in.(" + ",".join(CHAINS) + ")",
            "order": "chain_key.asc",
        },
    )

    lines = [
        "🛡 گزارش روزانه AEGIS Chain Intelligence",
        f"زمان گزارش: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}",
        "",
        f"رویدادهای انتقال ثبت‌شده: {total_transfers:,}",
        f"بدون ارزش دلاری: {no_usd:,}",
        f"بدون جهت خرید/فروش: {no_direction:,}",
        f"بدون برچسب DEX: {no_dex:,}",
        "",
        f"پروفایل کیف‌پول: {wallet_total:,}",
        f"دارای سابقه Swap ثبت‌شده: {wallet_with_swaps:,}",
        f"دارای رکورد Swap سودآور: {wallet_with_profit_records:,}",
        f"سیگنال Hunter ثبت‌شده: {hunter_signals:,}",
        "",
        "وضعیت پوشش شبکه‌ها:",
    ]

    for item in registry:
        state = "فعال" if item.get("enabled") else "غیرفعال"
        lines.append(
            f"• {item.get('display_name') or item.get('chain_key')}: "
            f"{state} | {item.get('coverage_status') or 'نامشخص'} | "
            f"آخرین رویداد: {fmt_time(item.get('last_event_at'))}"
        )

    lines.extend([
        "",
        "⚠️ تفسیر: انتقال دارایی لزوماً معامله، خرید، فروش یا سود نیست.",
        "امتیازهای کیف‌پول فعلی فعالیت‌محورند؛ برچسب سودآوری تأیید نشده است.",
        "این گزارش فقط خواندنی است و هیچ سفارش یا تغییری در ربات ایجاد نمی‌کند.",
    ])
    return "\n".join(lines)


def send_telegram(message):
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    response = requests.post(
        url,
        json={"chat_id": TELEGRAM_CHAT_ID, "text": message, "disable_web_page_preview": True},
        timeout=TIMEOUT,
    )
    response.raise_for_status()
    result = response.json()
    if not result.get("ok"):
        raise RuntimeError("Telegram rejected the report")


if __name__ == "__main__":
    try:
        send_telegram(build_report())
        print("AEGIS report sent to Telegram.")
    except Exception as exc:
        # Do not print credentials, response bodies, or request URLs.
        print(f"AEGIS Telegram report failed: {type(exc).__name__}: {exc}", file=sys.stderr)
        raise
