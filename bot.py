import os
import random
import string
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Updater, CommandHandler, MessageHandler, Filters, CallbackContext, CallbackQueryHandler

TOKEN = os.getenv("8457775345:AAHMfsBlJrHTSHomyt3-aZmggUtiI5vxOsw")
CHANNEL_USERNAME = os.getenv("@ashikalbumstelegram")  # example: @mychannel

# File storage (memory dict, production me database use karna chahiye)
file_store = {}

def generate_id(length=8):
    return ''.join(random.choices(string.ascii_letters + string.digits, k=length))

def start(update: Update, context: CallbackContext):
    update.message.reply_text("👋 Send me a file and I’ll give you a unique link to share.")

def save_file(update: Update, context: CallbackContext):
    if update.message.document:
        file_id = update.message.document.file_id
        unique_id = generate_id()
        file_store[unique_id] = file_id

        link = f"https://t.me/{context.bot.username}?start={unique_id}"
        update.message.reply_text(f"✅ File saved!\nHere’s your link:\n{link}")

def handle_link(update: Update, context: CallbackContext):
    args = context.args
    if not args:
        update.message.reply_text("Send me a file to get started.")
        return

    unique_id = args[0]
    if unique_id not in file_store:
        update.message.reply_text("❌ Link expired or invalid.")
        return

    # Check if user joined channel
    try:
        member = context.bot.get_chat_member(CHANNEL_USERNAME, update.effective_user.id)
        if member.status in ["member", "administrator", "creator"]:
            # Send file
            file_id = file_store[unique_id]
            context.bot.send_document(chat_id=update.effective_chat.id, document=file_id)
        else:
            ask_to_join(update)
    except:
        ask_to_join(update)

def ask_to_join(update: Update):
    keyboard = [[InlineKeyboardButton("📢 Join Channel", url=f"https://t.me/{CHANNEL_USERNAME[1:]}")]]
    reply_markup = InlineKeyboardMarkup(keyboard)
    update.message.reply_text("⚠️ Pehle hamara channel join karo phir dobara link click karo.", reply_markup=reply_markup)

def main():
    updater = Updater(TOKEN, use_context=True)
    dp = updater.dispatcher

    dp.add_handler(CommandHandler("start", start))
    dp.add_handler(MessageHandler(Filters.document, save_file))
    dp.add_handler(CommandHandler("start", handle_link, pass_args=True))

    updater.start_polling()
    updater.idle()

if name == "main":
    main()