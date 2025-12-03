import logging
from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from datetime import datetime, timedelta

# Логирование
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

# === ВАШ ТОКЕН ===
TOKEN = "8589096032:AAGZe-RJkkGXWR7RPMKv-qqdwsqiQuadIHA"  # ← ОБЯЗАТЕЛЬНО замените на свой!

# Словарь: когда пользователь последний раз отправил обращение
last_submission_time = {}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Только одна кнопка
    keyboard = [['Сообщить о проблеме']]
    reply_markup = ReplyKeyboardMarkup(keyboard, resize_keyboard=True, one_time_keyboard=True)
    await update.message.reply_text(
        "Привет! Если у вас возникла проблема — нажмите кнопку ниже.",
        reply_markup=reply_markup
    )

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.message.from_user
    user_id = user.id
    text = update.message.text.strip()

    # Игнорируем команды (например, /start)
    if text.startswith("/"):
        return

    # Если пользователь нажал кнопку "Сообщить о проблеме"
    if text == "Сообщить о проблеме":
        await update.message.reply_text(
            "Пожалуйста, опишите вашу проблему **в одном сообщении**.\n\n"
            "Рекомендуем указать:\n"
            "• Суть проблемы\n"
            "• Ваш @username (если хотите, чтобы мы могли связаться с вами)\n\n"
            "Отправьте сообщение прямо сейчас:"
        )
        return  # Ждём следующее сообщение

    # Проверка: не спам ли?
    now = datetime.now()
    if user_id in last_submission_time:
        last_time = last_submission_time[user_id]
        if now - last_time < timedelta(hours=6):
            remaining = timedelta(hours=6) - (now - last_time)
            total_seconds = int(remaining.total_seconds())
            hours = total_seconds // 3600
            minutes = (total_seconds % 3600) // 60

            if hours > 0:
                time_str = f"{hours} час"
                if 2 <= hours <= 4:
                    time_str += "а"
                elif hours >= 5:
                    time_str += "ов"
                if minutes > 0:
                    time_str += f" {minutes} минут"
            else:
                time_str = f"{minutes} минут"

            await update.message.reply_text(
                f"Вы уже отправляли обращение. Повторно можно через {time_str}."
            )
            return

    # Сохраняем обращение
    last_submission_time[user_id] = now
    log_entry = f"[{now.strftime('%Y-%m-%d %H:%M:%S')}] @{user.username or 'no_username'} (ID: {user_id}) — {text}\n"
    with open("support_log.txt", "a", encoding="utf-8") as f:
        f.write(log_entry)

    # Ответ пользователю
    await update.message.reply_text(
        "Ваша заявка на рассмотрении. Если мы не решим вашу проблему в течение 24 часов, "
        "пожалуйста, отправьте жалобу повторно."
    )

def main():
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    print("Бот запущен...")
    app.run_polling()

if __name__ == '__main__':
    main()