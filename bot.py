import os
import asyncio
from datetime import datetime
import pytz
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from dotenv import load_dotenv

load_dotenv()
TOKEN = os.getenv("BOT_TOKEN")

MSK = pytz.timezone("Europe/Moscow")
NHA_TRANG = pytz.timezone("Asia/Ho_Chi_Minh")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.lower()
    if "время" in text:
        now_msk = datetime.now(MSK).strftime("%H:%M:%S")
        now_vn = datetime.now(NHA_TRANG).strftime("%H:%M:%S")
        await update.message.reply_text(f"🇷🇺 Москва (МСК): {now_msk}\n🇻🇳 Нячанг: {now_vn}")

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Привет! Напиши \"время\" и я покажу время в Москве и Нячанге.")

def main():
    if not TOKEN:
        raise ValueError("Нужен BOT_TOKEN в переменных окружения")
    
    # Create event loop for Python 3.15+
    try:
        loop = asyncio.get_event_loop()
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
    
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    app.run_polling()

if __name__ == "__main__":
    main()