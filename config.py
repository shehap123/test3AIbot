import os
from dotenv import load_dotenv

load_dotenv()


def load_list(variable_name):
    value = os.getenv(variable_name, "")

    return [
        item.strip()
        for item in value.split(",")
        if item.strip()
    ]


# Telegram
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")

# Gemini API keys
GEMINI_API_KEYS = load_list("GEMINI_API_KEYS")

# Gemini models
GEMINI_MODELS = load_list("GEMINI_MODELS")

# Webhook
WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET")

RENDER_EXTERNAL_URL = os.getenv("RENDER_EXTERNAL_URL")


# التحقق من الإعدادات
if not TELEGRAM_BOT_TOKEN:
    raise ValueError("TELEGRAM_BOT_TOKEN غير موجود")

if not GEMINI_API_KEYS:
    raise ValueError("لم يتم توفير أي Gemini API Key")

if not GEMINI_MODELS:
    raise ValueError("لم يتم تحديد أي Gemini Model")

if not WEBHOOK_SECRET:
    raise ValueError("WEBHOOK_SECRET غير موجود")


print(f"Loaded {len(GEMINI_API_KEYS)} Gemini API keys")
print(f"Loaded {len(GEMINI_MODELS)} Gemini models")