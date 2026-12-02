"""Small Telegram launcher bot for the Orbit demo Mini App.

Uses only Python's standard library. The bot only replies to users who open it;
all account data and operations in the Mini App are fictitious and local.
"""

import json
import os
import time
import urllib.error
import urllib.request


TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
APP_URL = os.environ.get("TELEGRAM_MINI_APP_URL", "").strip()
API_ROOT = f"https://api.telegram.org/bot{TOKEN}/"


def api(method: str, payload: dict | None = None) -> dict:
    body = json.dumps(payload or {}).encode("utf-8")
    request = urllib.request.Request(
        API_ROOT + method,
        data=body,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=40) as response:
        result = json.loads(response.read().decode("utf-8"))
    if not result.get("ok"):
        raise RuntimeError(f"Telegram API error in {method}: {result.get('description', 'unknown error')}")
    return result["result"]


def send_app_button(chat_id: int) -> None:
    api("sendMessage", {
        "chat_id": chat_id,
        "text": (
            "Это демонстрационный терминал Orbit. Балансы и котировки вымышлены; "
            "пополнения и выплаты не выполняются. Откройте приложение кнопкой ниже."
        ),
        "reply_markup": {
            "inline_keyboard": [[{
                "text": "Открыть демо-приложение",
                "web_app": {"url": APP_URL},
            }]]
        },
    })


def main() -> None:
    if not TOKEN:
        raise SystemExit("Set TELEGRAM_BOT_TOKEN in the environment.")
    if not APP_URL.startswith("https://"):
        raise SystemExit("Set TELEGRAM_MINI_APP_URL to the public HTTPS URL of index.html.")

    api("setChatMenuButton", {
        "menu_button": {
            "type": "web_app",
            "text": "Открыть приложение",
            "web_app": {"url": APP_URL},
        }
    })
    print("Orbit demo bot is running. Send /start to your bot in a private chat.")

    offset = 0
    while True:
        try:
            updates = api("getUpdates", {
                "offset": offset,
                "timeout": 25,
                "allowed_updates": ["message"],
            })
            for update in updates:
                offset = update["update_id"] + 1
                message = update.get("message", {})
                chat = message.get("chat", {})
                text = message.get("text", "")
                if chat.get("type") == "private" and text.split(maxsplit=1)[0:1] in (["/start"], ["/app"]):
                    send_app_button(chat["id"])
        except (urllib.error.URLError, TimeoutError, RuntimeError, json.JSONDecodeError) as error:
            print(f"Telegram connection error: {error}")
            time.sleep(3)


if __name__ == "__main__":
    main()
