import os
import logging
from telegram import Update, ReplyKeyboardMarkup, KeyboardButton
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)

PHONE = "89870073222"

keyboard = ReplyKeyboardMarkup(
    [
        [KeyboardButton("🚗 Оставить заявку")],
        [KeyboardButton("📞 Позвонить нам"), KeyboardButton("ℹ️ Наши услуги")],
    ],
    resize_keyboard=True,
)

async def show_chat_id(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat = update.effective_chat
    if chat:
        logging.warning("CHAT_ID: %s | TYPE: %s", chat.id, chat.type)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await show_chat_id(update, context)
    await update.message.reply_text(
        "Здравствуйте! 👋\n\n"
        "Вы обратились в компанию «Первый аварийный».\n"
        "Помогаем после ДТП: независимая экспертиза, ОСАГО "
        "и сопровождение до получения страховой выплаты.\n\n"
        "Выберите нужный пункт:",
        reply_markup=keyboard,
    )

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await start(update, context)

async def contact(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(f"📞 Позвоните нам: +{PHONE}")

async def request(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Чтобы оставить заявку, напишите, пожалуйста:\n"
        "1. Как вас зовут?\n"
        "2. Ваш номер телефона?\n"
        "3. Когда произошло ДТП?\n"
        "4. Что случилось со страховой выплатой?"
    )

async def services(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🚗 Наши услуги:\n\n"
        "• Независимая оценка ущерба после ДТП.\n"
        "• Помощь при занижении выплаты ОСАГО.\n"
        "• Сопровождение от ДТП до получения выплаты.\n"
        "• Консультация специалистов."
    )

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await show_chat_id(update, context)
    text = update.message.text

    if text == "🚗 Оставить заявку":
        await request(update, context)
    elif text == "📞 Позвонить нам":
        await contact(update, context)
    elif text == "ℹ️ Наши услуги":
        await services(update, context)
    else:
        await update.message.reply_text(
            "Спасибо! Чтобы оставить заявку, нажмите «🚗 Оставить заявку»."
        )

def main():
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    if not token:
        raise RuntimeError("Не задан TELEGRAM_BOT_TOKEN")

    app = Application.builder().token(token).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("contact", contact))
    app.add_handler(CommandHandler("request", request))
    app.add_handler(CommandHandler("services", services))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    app.run_polling()

if __name__ == "__main__":
    main()
