import requests

from config import TELEGRAM_BOT_TOKEN

TELEGRAM_API_URL = (
    f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}"
)


def send_message(chat_id, message):

    url = f"{TELEGRAM_API_URL}/sendMessage"

    data = {
        "chat_id": chat_id,
        "text": message
    }

    try:

        response = requests.post(
            url,
            json=data,
            timeout=20
        )

        response.raise_for_status()

        return response.json()

    except requests.RequestException as error:

        print("Telegram Error:", error)

        return None