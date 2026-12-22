from flask import Flask, request, jsonify

from config import (
    WEBHOOK_SECRET,
    RENDER_EXTERNAL_URL,
    TELEGRAM_BOT_TOKEN
)

from gemini_service import ask_gemini
from telegram_service import send_message

import requests


app = Flask(__name__)


@app.route("/", methods=["GET"])
def home():

    return jsonify({
        "status": "running",
        "message": "Telegram AI Bot is working"
    })


@app.route("/webhook", methods=["POST"])
def webhook():

    # التحقق من سر الـ Webhook
    received_secret = request.headers.get(
        "X-Telegram-Bot-Api-Secret-Token"
    )

    if received_secret != WEBHOOK_SECRET:
        return jsonify({"error": "Unauthorized"}), 403

    data = request.get_json(silent=True) or {}

    message = data.get("message")

    if not message:
        return jsonify({"status": "ignored"}), 200

    chat = message.get("chat", {})
    chat_id = chat.get("id")

    text = message.get("text", "")

    if not chat_id or not text:
        return jsonify({"status": "ignored"}), 200

    # التعامل مع أمر البداية
    if text == "/start":

        send_message(
            chat_id,
            "مرحباً بك في مساعد البرمجة الذكي 🤖\n\n"
            "أرسل سؤالك البرمجي وسأساعدك في الإجابة عنه."
        )

        return jsonify({"status": "success"}), 200

    # التعامل مع أمر المساعدة
    if text == "/help":

        send_message(
            chat_id,
            "يمكنك إرسال:\n"
            "- سؤال عن البرمجة\n"
            "- كود تريد شرحه\n"
            "- رسالة خطأ تريد حلها"
        )

        return jsonify({"status": "success"}), 200

    # إرسال السؤال إلى Gemini
    answer = ask_gemini(text)

    # إرسال الإجابة إلى Telegram
    send_message(chat_id, answer)

    return jsonify({"status": "success"}), 200


def set_webhook():

    if not RENDER_EXTERNAL_URL:
        print("لم يتم تحديد RENDER_EXTERNAL_URL")
        return

    url = (
        f"https://api.telegram.org/"
        f"bot{TELEGRAM_BOT_TOKEN}/setWebhook"
    )

    payload = {
        "url": f"{RENDER_EXTERNAL_URL.rstrip('/')}/webhook",
        "secret_token": WEBHOOK_SECRET
    }

    try:

        response = requests.post(
            url,
            json=payload,
            timeout=20
        )

        print("Webhook Result:", response.json())

    except requests.RequestException as error:

        print("Webhook Error:", error)


if __name__ == "__main__":

    set_webhook()

    app.run(
        host="0.0.0.0",
        port=5000,
        debug=False
    )