from google import genai

from config import GEMINI_API_KEYS, GEMINI_MODELS

from itertools import product
from threading import Lock


# إعدادات المساعد
SYSTEM_PROMPT = """
أنت مساعد ذكاء اصطناعي متخصص في البرمجة.

مهامك:

1. شرح مفاهيم البرمجة بطريقة مبسطة.
2. اكتشاف الأخطاء البرمجية والمساعدة في حلها.
3. تقديم أمثلة عملية.
4. شرح الأكواد خطوة بخطوة.
5. المساعدة في لغات البرمجة المختلفة.
6. استخدام اللغة العربية في الإجابة ما لم يطلب المستخدم غير ذلك.

يجب أن تكون إجاباتك واضحة ومنظمة.
"""


# إنشاء جميع التركيبات الممكنة
API_COMBINATIONS = list(
    product(GEMINI_API_KEYS, GEMINI_MODELS)
)


# مؤشر بداية المحاولة
current_index = 0

# حماية المؤشر عند تعدد الطلبات
rotation_lock = Lock()


def get_start_index():

    global current_index

    with rotation_lock:

        start = current_index

        current_index = (
            current_index + 1
        ) % len(API_COMBINATIONS)

        return start


def is_retryable_error(error):

    """
    تحديد الأخطاء التي تستدعي الانتقال
    إلى مفتاح أو نموذج آخر.
    """

    status = (
        getattr(error, "code", None)
        or getattr(error, "status_code", None)
    )

    message = str(error).lower()

    retryable_statuses = {
        401, 403, 404, 408,
        429, 500, 502, 503, 504
    }

    if status in retryable_statuses:
        return True

    retryable_messages = [
        "quota",
        "resource_exhausted",
        "rate limit",
        "rate_limit",
        "too many requests",
        "api key not valid",
        "invalid api key",
        "permission denied",
        "unauthorized",
        "not found",
        "model is not found",
        "model not found",
        "service unavailable",
        "internal server error",
        "overloaded",
        "deadline exceeded",
        "temporarily unavailable"
    ]

    return any(
        keyword in message
        for keyword in retryable_messages
    )


def ask_gemini(question):

    """
    تجربة المفاتيح والنماذج بالتتابع
    حتى نحصل على إجابة ناجحة.
    """

    start_index = get_start_index()

    total = len(API_COMBINATIONS)

    last_error = None

    prompt = f"""
{SYSTEM_PROMPT}

سؤال المستخدم:

{question}
"""

    for attempt in range(total):

        index = (start_index + attempt) % total

        api_key, model = API_COMBINATIONS[index]

        try:

            print(
                f"Gemini attempt {attempt + 1}/{total}"
            )

            print(f"Using model: {model}")

            client = genai.Client(
                api_key=api_key
            )

            response = client.models.generate_content(
                model=model,
                contents=prompt
            )

            answer = response.text

            if not answer:
                raise RuntimeError(
                    "Gemini returned an empty response"
                )

            print("Gemini request succeeded")

            return answer

        except Exception as error:

            last_error = error

            print(
                f"Gemini attempt failed: {type(error).__name__}"
            )

            if not is_retryable_error(error):

                print(
                    "Error is not retryable. Stopping."
                )

                break

            print(
                "Switching to the next API/model combination..."
            )

    print("All available Gemini combinations failed.")

    print(
        "Last error:",
        type(last_error).__name__ if last_error else "Unknown"
    )

    return (
        "عذراً، خدمة الذكاء الاصطناعي غير متاحة حالياً.\n"
        "تمت تجربة المفاتيح والنماذج المتوفرة، "
        "يرجى المحاولة لاحقاً."
    )