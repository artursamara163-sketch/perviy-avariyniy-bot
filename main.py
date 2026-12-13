
import os
import logging

from telegram import (
    Update,
    ReplyKeyboardMarkup,
    KeyboardButton,
    ReplyKeyboardRemove,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
)
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    ConversationHandler,
    ContextTypes,
    filters,
)

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)

PHONE = "89870073222"

NAME, PHONE_STATE, LOCATION, DESCRIPTION = range(4)

main_keyboard = ReplyKeyboardMarkup(
    [
        [KeyboardButton("🚨 Вызвать аварийного комиссара")],
        [KeyboardButton("🚗 Оставить заявку")],
        [
            KeyboardButton("📞 Позвонить нам"),
            KeyboardButton("ℹ️ Наши услуги"),
        ],
    ],
    resize_keyboard=True,
)

phone_keyboard = ReplyKeyboardMarkup(
    [
        [KeyboardButton("📱 Отправить мой номер", request_contact=True)],
        [KeyboardButton("✍️ Ввести номер вручную")],
    ],
    resize_keyboard=True,
    one_time_keyboard=True,
)

location_keyboard = ReplyKeyboardMarkup(
    [
        [KeyboardButton("📍 Отправить геопозицию", request_location=True)],
        [KeyboardButton("✍️ Ввести адрес вручную")],
    ],
    resize_keyboard=True,
    one_time_keyboard=True,
)


def request_keyboard():
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton(
                "🟡 Принять заявку",
                callback_data="claim"
            )
        ],
        [
            InlineKeyboardButton(
                "📞 Связались с клиентом",
                callback_data="contacted"
            )
        ],
        [
            InlineKeyboardButton(
                "✅ Заявка закрыта",
                callback_data="closed"
            )
        ],
    ])


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.effective_message.reply_text(
        "Здравствуйте! 👋\n\n"
        "Вы обратились в компанию «Первый аварийный».\n\n"
        "Помогаем после ДТП: независимая экспертиза, "
        "ОСАГО и сопровождение до получения страховой выплаты.\n\n"
        "Выберите нужный пункт:",
        reply_markup=main_keyboard,
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await start(update, context)


async def contact(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.effective_message.reply_text(
        f"📞 Позвоните нам: +{PHONE}",
        reply_markup=main_keyboard,
    )


async def services(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.effective_message.reply_text(
        "🚗 Наши услуги:\n\n"
        "• Независимая оценка ущерба после ДТП.\n"
        "• Помощь при занижении выплаты ОСАГО.\n"
        "• Сопровождение от ДТП до получения выплаты.\n"
        "• Консультация специалистов.",
        reply_markup=main_keyboard,
    )


async def topic_id(update: Update, context: ContextTypes.DEFAULT_TYPE):
    message = update.effective_message

    if message:
        logging.info(
            "TOPIC CHECK: chat_id=%s, thread_id=%s, chat_type=%s",
            update.effective_chat.id,
            message.message_thread_id,
            update.effective_chat.type,
        )

        await message.reply_text(
            f"ID группы: {update.effective_chat.id}\n"
            f"ID темы: {message.message_thread_id}"
        )


async def debug_group_message(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
):
    message = update.effective_message

    if message:
        logging.info(
            "GROUP MESSAGE RECEIVED: chat_id=%s, thread_id=%s, "
            "user_id=%s, text=%s",
            update.effective_chat.id,
            message.message_thread_id,
            update.effective_user.id if update.effective_user else None,
            message.text or "[не текстовое сообщение]",
        )


async def begin_request(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
):
    text = update.message.text

    if text == "🚨 Вызвать аварийного комиссара":
        context.user_data["request_type"] = "СРОЧНЫЙ ВЫЗОВ КОМИССАРА"
    else:
        context.user_data["request_type"] = "ОБЫЧНАЯ ЗАЯВКА"

    context.user_data["location"] = None

    await update.message.reply_text(
        "📝 Давайте оформим заявку.\n\n"
        "Как вас зовут?",
        reply_markup=ReplyKeyboardRemove(),
    )
    return NAME


async def get_name(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["client_name"] = update.message.text.strip()

    await update.message.reply_text(
        "📱 Отправьте свой номер телефона кнопкой ниже "
        "или введите его вручную.",
        reply_markup=phone_keyboard,
    )
    return PHONE_STATE


async def get_phone(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.contact:
        if update.message.contact.user_id not in (
            None,
            update.effective_user.id,
        ):
            await update.message.reply_text(
                "Пожалуйста, отправьте свой собственный номер."
            )
            return PHONE_STATE

        phone = update.message.contact.phone_number

    else:
        phone = update.message.text.strip()

        if phone == "✍️ Ввести номер вручную":
            await update.message.reply_text(
                "Введите ваш номер телефона:"
            )
            return PHONE_STATE

    context.user_data["client_phone"] = phone

    await update.message.reply_text(
        "📍 Теперь отправьте геопозицию места ДТП "
        "кнопкой ниже.\n\n"
        "Если не получается, нажмите «Ввести адрес вручную» "
        "и напишите адрес или ближайший ориентир.",
        reply_markup=location_keyboard,
    )
    return LOCATION


async def get_location(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.location:
        loc = update.message.location
        context.user_data["location"] = (
            f"Геопозиция: https://maps.google.com/?q={loc.latitude},{loc.longitude}\n"
            f"Координаты: {loc.latitude}, {loc.longitude}"
        )
    else:
        address = update.message.text.strip()

        if address == "✍️ Ввести адрес вручную":
            await update.message.reply_text(
                "Напишите адрес ДТП или ближайший ориентир."
            )
            return LOCATION

        context.user_data["location"] = f"Адрес: {address}"

    await update.message.reply_text(
        "✍️ Кратко опишите, что произошло.\n\n"
        "Например: столкновение двух автомобилей, "
        "есть ли пострадавшие, оформлена ли авария.",
        reply_markup=ReplyKeyboardRemove(),
    )
    return DESCRIPTION


async def get_description(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
):
    description = update.message.text.strip()

    group_id = os.getenv("TELEGRAM_GROUP_ID")
    topic_id_value = os.getenv("TELEGRAM_TOPIC_ID")

    if not group_id:
        await update.message.reply_text(
            "Извините, сейчас не удалось отправить заявку. "
            "Позвоните нам: +79870073222",
            reply_markup=main_keyboard,
        )
        return ConversationHandler.END

    client = update.effective_user
    username = f"@{client.username}" if client.username else "не указан"

    message = (
        "🚨 НОВАЯ ЗАЯВКА — ПЕРВЫЙ АВАРИЙНЫЙ\n\n"
        f"Тип: {context.user_data.get('request_type')}\n"
        f"Имя: {context.user_data.get('client_name')}\n"
        f"Телефон: {context.user_data.get('client_phone')}\n"
        f"Telegram: {username}\n"
        f"{context.user_data.get('location')}\n\n"
        f"Описание: {description}\n\n"
        "Статус: 🆕 Новая заявка"
    )

    try:
        send_args = {
            "chat_id": int(group_id),
            "text": message,
            "reply_markup": request_keyboard(),
        }

        if topic_id_value:
            send_args["message_thread_id"] = int(topic_id_value)

        await context.bot.send_message(**send_args)

    except Exception:
        logging.exception("Не удалось отправить заявку в группу")
        await update.message.reply_text(
            "Не удалось отправить заявку. "
            "Пожалуйста, позвоните нам: +79870073222",
            reply_markup=main_keyboard,
        )
        return ConversationHandler.END

    await update.message.reply_text(
        "✅ Ваша заявка успешно отправлена!\n\n"
        "Специалист компании «Первый аварийный» "
        "свяжется с вами.\n\n"
        "Спасибо за обращение!",
        reply_markup=main_keyboard,
    )

    context.user_data.clear()
    return ConversationHandler.END


async def request_status(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
):
    query = update.callback_query
    await query.answer()

    action = query.data
    user = query.from_user
    employee = user.full_name

    current_text = query.message.text or ""

    if "Статус:" in current_text:
        current_text = current_text.split("Статус:")[0].rstrip()

    if action == "claim":
        status = f"🟡 Заявку принял: {employee}"

    elif action == "contacted":
        status = f"📞 С клиентом связались: {employee}"

    elif action == "closed":
        status = f"✅ Заявку закрыл: {employee}"

    else:
        return

    await query.edit_message_text(
        text=f"{current_text}\n\nСтатус: {status}",
        reply_markup=request_keyboard(),
    )


async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.clear()
    await update.message.reply_text(
        "Оформление заявки отменено.",
        reply_markup=main_keyboard,
    )
    return ConversationHandler.END


def main():
    token = os.getenv("TELEGRAM_BOT_TOKEN")

    if not token:
        raise RuntimeError("Не задан TELEGRAM_BOT_TOKEN")

    app = Application.builder().token(token).build()

    conversation = ConversationHandler(
        entry_points=[
            MessageHandler(
                filters.Regex(
                    r"^(🚨 Вызвать аварийного комиссара|🚗 Оставить заявку)$"
                ) & filters.ChatType.PRIVATE,
                begin_request,
            )
        ],
        states={
            NAME: [
                MessageHandler(
                    filters.TEXT & ~filters.COMMAND,
                    get_name,
                )
            ],
            PHONE_STATE: [
                MessageHandler(filters.CONTACT, get_phone),
                MessageHandler(
                    filters.TEXT & ~filters.COMMAND,
                    get_phone,
                ),
            ],
            LOCATION: [
                MessageHandler(filters.LOCATION, get_location),
                MessageHandler(
                    filters.TEXT & ~filters.COMMAND,
                    get_location,
                ),
            ],
            DESCRIPTION: [
                MessageHandler(
                    filters.TEXT & ~filters.COMMAND,
                    get_description,
                )
            ],
        },
        fallbacks=[CommandHandler("cancel", cancel)],
        allow_reentry=True,
    )

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("contact", contact))
    app.add_handler(CommandHandler("services", services))
    app.add_handler(CommandHandler("topicid", topic_id))
    app.add_handler(CallbackQueryHandler(request_status))
    app.add_handler(conversation)

    app.add_handler(
        MessageHandler(
            filters.ChatType.GROUPS & filters.ALL,
            debug_group_message,
        )
    )

    app.run_polling()


if __name__ == "__main__":
    main()
