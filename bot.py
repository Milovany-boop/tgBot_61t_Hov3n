import logging
import aiohttp
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes
import config

# Логирование
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Функция обращения к Ollama
async def ask_ollama(prompt: str) -> str:
    """Отправляет запрос к Ollama и возвращает ответ."""
    payload = {
        "model": config.MODEL_NAME,
        "prompt": prompt,
        "stream": False,
        "options": {
            "temperature": 0.3,      # низкая температура для фактов
            "max_tokens": 300
        }
    }
    try:
        async with aiohttp.ClientSession() as session:
            async with session.post(config.OLLAMA_URL, json=payload, timeout=30) as resp:
                data = await resp.json()
                return data.get("response", "Не удалось получить блядский ответ, иди нахуй у тебя вопрос хуйни.")
    except Exception as e:
        logger.error(f"Ollama error: {e}")
        return f"Ошибка: {e}"

# Команда /start
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Ку бродяги и саламоны!!! Я ии для поиска в тг, задавай вопросы.\n"
        "Отправь /search <вопрос> — я бля буду дам точный ответ на твой тупорылый вопрос."
    )

# Команда /search
async def search_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    question = " ".join(context.args)
    if not question:
        await update.message.reply_text("Ты тупой? Для даунов же написал укажите вопрос после /search.\nПример: /search сколько см у Эпштейна?")
        return

    thinking = await update.message.reply_text("🔍 Ищу ответ, мудак")
    prompt = f"Ответь на вопрос максимально кратко и точно, только факты. Не добавляй лишнего текста.\nВопрос: {question}\nОтвет:"
    answer = await ask_ollama(prompt)
    await thinking.edit_text(answer)

# Главная функция
def main():
    # Инициализация базы данных (не требуется, но можно оставить для будущего)
    # init_db()

    app = Application.builder().token(config.TELEGRAM_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("search", search_command))

    logger.info("Дали жизни")
    app.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()