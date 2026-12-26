import json
import os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, MessageHandler, CommandHandler, filters, ContextTypes

# ================= CONFIG - READY ✅ =================
BOT_TOKEN = 9125203826:AAGOAz5Va7CP8Fy-RcMQ9vlKZny2I33zyqI
MAIN_CHANNEL_ID = -1005952095129      # Main Channel
STORAGE_CHANNEL_ID = -1005713958659   # Uploading / Storage Channel
ADMIN_ID = 8589960703                 # Chamod
FORCE_JOIN_CHANNEL = @⛩️影の世界 • Kage no Sekai 🖤⛩️  # Ube Main Channel Username eka methanata danna
DB_FILE = "database.json"
# ====================================================

def load_db():
    if os.path.exists(DB_FILE):
        with open(DB_FILE, "r") as f:
            return json.load(f)
    return {}

def save_db(data):
    with open(DB_FILE, "w") as f:
        json.dump(data, f)

file_db = load_db()

async def is_joined(context, user_id):
    try:
        member = await context.bot.get_chat_member(FORCE_JOIN_CHANNEL, user_id)
        return member.status in ["member", "administrator", "creator"]
    except:
        return False

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if not context.args:
        text = (
            "Welcome to Tanjiro.\n\n"
            "Your Anime Library.\n"
            "Browse the channel and tap Download to get episodes."
        )
        await update.message.reply_text(text)
        return

    if not await is_joined(context, user_id):
        keyboard = [
            [InlineKeyboardButton("Join Channel", url=f"https://t.me/{FORCE_JOIN_CHANNEL.replace('@','')}")],
            [InlineKeyboardButton("I Joined - Try Again", url=f"https://t.me/{(await context.bot.get_me()).username}?start={context.args[0]}")]
        ]
        await update.message.reply_text(
            "Please join our channel to access this file.",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )
        return

    file_key = context.args[0]
    if file_key in file_db:
        await context.bot.copy_message(
            chat_id=update.effective_chat.id,
            from_chat_id=STORAGE_CHANNEL_ID,
            message_id=file_db[file_key]
        )
    else:
        await update.message.reply_text("This file is no longer available.")

async def handle_upload(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        return

    sent = await context.bot.copy_message(
        chat_id=STORAGE_CHANNEL_ID,
        from_chat_id=update.effective_chat.id,
        message_id=update.message.message_id
    )

    file_key = f"ep_{sent.message_id}"
    file_db[file_key] = sent.message_id
    save_db(file_db)

    bot_username = (await context.bot.get_me()).username
    download_link = f"https://t.me/{bot_username}?start={file_key}"
    keyboard = [[InlineKeyboardButton("📥 Download Episode", url=download_link)]]

    raw_caption = update.message.caption or "New Episode"
    channel_caption = (
        f"{raw_caption}\n"
        f"━━━━━━━━━━━━━━━\n"
        f"Quality : 1080p\n"
        f"Audio : Japanese | Sub : English\n"
        f"━━━━━━━━━━━━━━━\n"
        f"Tap below to download."
    )

    try:
        if update.message.photo:
            await context.bot.send_photo(chat_id=MAIN_CHANNEL_ID, photo=update.message.photo[-1].file_id, caption=channel_caption, reply_markup=InlineKeyboardMarkup(keyboard))
        elif update.message.video:
            await context.bot.send_video(chat_id=MAIN_CHANNEL_ID, video=update.message.video.file_id, caption=channel_caption, reply_markup=InlineKeyboardMarkup(keyboard))
        elif update.message.document:
            await context.bot.send_document(chat_id=MAIN_CHANNEL_ID, document=update.message.document.file_id, caption=channel_caption, reply_markup=InlineKeyboardMarkup(keyboard))
    except Exception as e:
        await update.message.reply_text(f"Post failed: {e}")
        return

    await update.message.reply_text(f"Published Successfully.\nLink: {download_link}")

def main():
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.PHOTO | filters.VIDEO | filters.Document.ALL, handle_upload))
    print("Tanjiro Bot is running...")
    app.run_polling()

if __name__ == "__main__":
    main()
