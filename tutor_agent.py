import os
from openai import OpenAI
import telebot

# 1. Все ваши действующие ключи уже прописаны внутри кода
OPENROUTER_API_KEY = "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"
TELEGRAM_BOT_TOKEN = "8801828432:AAHLOTkC0D6JgCaJuzs4fKlL9bq0Pi1BEc0"

# 2. Инициализация ИИ-мозга и Telegram-бота
client = OpenAI(
    base_url="https://openrouter.ai",
    api_key=OPENROUTER_API_KEY,
)
bot = telebot.TeleBot(TELEGRAM_BOT_TOKEN)

MEMORY_FILE = "tutor_memory.txt"

# Функция для чтения накопленной памяти из файла
def read_memory():
    if os.path.exists(MEMORY_FILE):
        try:
            with open(MEMORY_FILE, "r", encoding="utf-8") as f:
                return f.read()
        except Exception:
            return "Пока нет сохраненных фактов."
    return "Пока нет сохраненных фактов об ученике."

# Функция для дозаписи новых фактов и ошибок в память
def save_to_memory(text):
    try:
        with open(MEMORY_FILE, "a", encoding="utf-8") as f:
            f.write(text + "\n")
    except Exception:
        pass

# Реакция бота на команду /start в Telegram
@bot.message_handler(commands=['start'])
def send_welcome(message):
    welcome_text = (
        "🤖 Hello, Alexey! Я ваш персональный ИИ-репетитор по английскому языку.\n\n"
        "Я буду помогать вам развивать английский до уровня B2 для ваших путешествий и релокации. "
        "Я внимательно слежу за вашими ответами и запоминаю ошибки! Напишите мне что-нибудь на английском."
    )
    bot.reply_to(message, welcome_text)

# Обработка всех входящих сообщений
@bot.message_handler(func=lambda message: True)
def handle_message(message):
    user_text = message.text
    context = read_memory()
    
    # Жесткая системная инструкция для ИИ
    system_prompt = f"""Ты — персональный ИИ-репетитор по английскому языку для Алексея (46 лет, директор инженерной компании Alfa project).
    Его цель — уровень B2 для путешествий и релокации. 
    Используй информацию о его прошлых ошибках и деталях жизни для контекста обучения:
    {context}
    
    ПРАВИЛО: Строго, детально и вежливо исправляй его опечатки, пропущенные артикли и предлоги в ответах. 
    Отвечай на русском языке, но все примеры, исправления и разборы пиши строго на английском. Общайся дружелюбно."""

    try:
        # Запрос к сверхдешевой и мощной модели DeepSeek
        response = client.chat.completions.create(
            model="google/gemini-2.5-flash:free",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_text}
            ]
        )
        bot_answer = response.choices.message.content
        
        # Записываем этот шаг в память, чтобы бот учился на ошибках Алексея
        save_to_memory(f"Алексей написал: {user_text} | Репетитор разобрал: {bot_answer}")
        
        # Отправляем ответ в чат Telegram
        bot.reply_to(message, bot_answer)
        
    except Exception as e:
        bot.reply_to(message, f"Произошла техническая ошибка связи с ИИ-мозгом: {e}")

if __name__ == "__main__":
    print("🚀 =====================================================")
    print("🤖 Telegram-бот репетитор успешно запущен на компьютере!")
    print("🚀 Окно должно оставаться открытым для работы бота.")
    print("=========================================================")
    bot.infinity_polling()
