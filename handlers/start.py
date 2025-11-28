from telegram import Update
from telegram.ext import ContextTypes
from utils.subscription import get_all_channels_keyboard_with_status

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = await get_all_channels_keyboard_with_status(context.bot, update.message.from_user.id)
    
    await update.message.reply_text(
        "Welcome! 👋\n\n"
        "To download videos/photos from X (Twitter), subscribe to our channels:\n\n"
        "✅ = Already subscribed\n"
        "❌ = Not subscribed yet\n\n"
        "After subscribing, just send the X link and the bot will automatically check your subscription.",
        reply_markup=keyboard
    )

async def check_subscription(update: Update, context: ContextTypes.DEFAULT_TYPE):
    pass
