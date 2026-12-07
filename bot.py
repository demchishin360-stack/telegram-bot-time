import os
import asyncio
from datetime import datetime
import pytz
from telegram import Update, InlineKeyboardMarkup, InlineKeyboardButton, InlineQueryResultArticle, InputTextMessageContent
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, InlineQueryHandler, ContextTypes
from dotenv import load_dotenv

load_dotenv()
TOKEN = os.getenv("BOT_TOKEN")

MSK = pytz.timezone("Europe/Moscow")
NHA_TRANG = pytz.timezone("Asia/Ho_Chi_Minh")

# Inline-клавиатура с callback_data
inline_keyboard = InlineKeyboardMarkup([
    [InlineKeyboardButton("🕐 Время", callback_data="show_time")]
])

async def send_time(update: Update, context: ContextTypes.DEFAULT_TYPE, chat_id: int):
    # Удаляем прошлое сообщение бота, если было
    last_msg_id = context.user_data.get("last_time_msg_id")
    if last_msg_id:
        try:
            await context.bot.delete_message(chat_id=chat_id, message_id=last_msg_id)
        except Exception:
            pass  # сообщение уже удалено или нет прав

    now_msk = datetime.now(MSK).strftime("%H:%M:%S")
    now_vn = datetime.now(NHA_TRANG).strftime("%H:%M:%S")
    text = f"🇷🇺 Москва (МСК): {now_msk}\n🇻🇳 Нячанг: {now_vn}"

    msg = await context.bot.send_message(
        chat_id=chat_id,
        text=text,
        reply_markup=inline_keyboard
    )
    # Сохраняем ID нового сообщения
    context.user_data["last_time_msg_id"] = msg.message_id

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Привет! Нажми кнопку 🕐 Время и я покажу время в Москве и Нячанге.\n"
        "Предыдущее время будет удалено автоматически.",
        reply_markup=inline_keyboard
    )

async def time_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Команда /time — работает в личке и в группах"""
    await send_time(update, context, update.effective_chat.id)

async def inline_time(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Inline-режим: @бот время — выдаёт время прямо в чате"""
    query = update.inline_query.query.lower()
    if "время" not in query and query != "":
        return
    now_msk = datetime.now(MSK).strftime("%H:%M:%S")
    now_vn = datetime.now(NHA_TRANG).strftime("%H:%M:%S")
    text = f"🇷🇺 Москва (МСК): {now_msk}\n🇻🇳 Нячанг: {now_vn}"
    result = InlineQueryResultArticle(
        id="time",
        title="Время (МСК и Нячанг)",
        input_message_content=InputTextMessageContent(message_text=text),
        description=f"МСК: {now_msk} | Нячанг: {now_vn}",
        thumb_url="https://cdn-icons-png.flaticon.com/512/1055/1055652.png",
    )
    await update.inline_query.answer([result], cache_time=1)

async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()  # убираем "часики" на кнопке
    if query.data == "show_time":
        await send_time(update, context, query.message.chat_id)

def main():
    if not TOKEN:
        raise ValueError("Нужен BOT_TOKEN в переменных окружения")
    
    try:
        loop = asyncio.get_event_loop()
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
    
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("time", time_command))
    app.add_handler(CallbackQueryHandler(button_callback))
    app.add_handler(InlineQueryHandler(inline_time))
    app.run_polling()

if __name__ == "__main__":
    main()