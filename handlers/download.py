from telegram import Update
from telegram.ext import ContextTypes
from utils.subscription import check_all_subscriptions, get_all_channels_keyboard_with_status
from utils.downloader import download_twitter_video
import os

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    text = update.message.text
    
    if not text.startswith("http"):
        return
    
    # Validasi hanya link X/Twitter
    if "x.com" not in text and "twitter.com" not in text:
        await update.message.reply_text(
            "❌ Invalid link!\n\n"
            "Please send only X (Twitter) links.\n"
            "Example: https://x.com/username/status/..."
        )
        return
    
    # CEK SUBSCRIPTION OTOMATIS
    unsubscribed = await check_all_subscriptions(context.bot, user_id)
    
    # Jika ada yang belum subscribe
    if unsubscribed:
        channel_list = "\n".join([f"❌ {ch['name']}" for ch in unsubscribed])
        keyboard = await get_all_channels_keyboard_with_status(context.bot, user_id)
        
        await update.message.reply_text(
            f"⚠️ Please subscribe to all channels:\n\n{channel_list}\n\n"
            f"✅ = Subscribed\n❌ = Not subscribed\n\n"
            f"After subscribing, send the link again.",
            reply_markup=keyboard
        )
        return
    
    # Jika sudah subscribe semua, langsung download
    msg = await update.message.reply_text("⏳ Downloading...")
    
    try:
        result, media_type = download_twitter_video(text)
        
        if result:
            if media_type == "video":
                with open(result, 'rb') as video:
                    await update.message.reply_video(video, supports_streaming=True)
                os.remove(result)
            elif media_type == "photo":
                for photo_path in result:
                    with open(photo_path, 'rb') as photo:
                        await update.message.reply_photo(photo)
                    os.remove(photo_path)
            await msg.delete()
        else:
            await msg.edit_text("❌ Failed to download. The tweet may not contain media or the link is invalid.")
    except Exception as e:
        await msg.edit_text(f"❌ Error: {str(e)[:100]}")
