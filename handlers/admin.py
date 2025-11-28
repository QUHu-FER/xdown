from telegram import Update
from telegram.ext import ContextTypes, ConversationHandler
from config import ADMIN_USERNAME, ADMIN_PASSWORD
from database import db
import os

PASSWORD, PROMO_LINK, BROADCAST_MSG = range(3)

async def din_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.from_user.username != ADMIN_USERNAME:
        return ConversationHandler.END
    
    if db.is_admin_authenticated(update.message.from_user.id):
        await show_admin_menu(update)
        return ConversationHandler.END
    
    await update.message.reply_text("Enter admin password:")
    return PASSWORD

async def check_password(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.text == ADMIN_PASSWORD:
        db.authenticate_admin(update.message.from_user.id)
        await show_admin_menu(update)
        return ConversationHandler.END
    else:
        await update.message.reply_text("Wrong password!")
        return ConversationHandler.END

async def show_admin_menu(update):
    menu = (
        "🔧 Admin Menu:\n\n"
        "/promosi - Add promoted channel\n"
        "/broadcast - Send broadcast message\n"
        "/listpromosi - List all promoted channels\n"
        "/delpromosi <number> - Delete promoted channel"
    )
    await update.message.reply_text(menu)

async def promosi_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not db.is_admin_authenticated(update.message.from_user.id):
        return ConversationHandler.END
    
    await update.message.reply_text("Send the channel/group link:")
    return PROMO_LINK

async def save_promo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    link = update.message.text
    
    # Validasi link
    if not link.startswith("http"):
        await update.message.reply_text("❌ Invalid link! Please send a valid channel/group link.")
        return ConversationHandler.END
    
    # Extract username dari link
    username = link.split("/")[-1].replace("@", "").strip()
    
    # Verifikasi channel/group ada
    try:
        chat = await context.bot.get_chat(f"@{username}")
        name = chat.title if chat.title else username
        
        # Simpan dengan format yang benar
        clean_url = link.replace("https://", "").replace("http://", "").strip()
        db.add_promoted_channel(name, clean_url)
        
        await update.message.reply_text(
            f"✅ Successfully added:\n"
            f"Name: {name}\n"
            f"URL: {clean_url}\n"
            f"Type: {chat.type}"
        )
    except Exception as e:
        await update.message.reply_text(
            f"⚠️ Warning: Could not verify channel, but added anyway.\n"
            f"Username: {username}\n"
            f"Error: {str(e)}"
        )
        clean_url = link.replace("https://", "").replace("http://", "").strip()
        db.add_promoted_channel(username, clean_url)
    
    return ConversationHandler.END

async def list_promosi(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not db.is_admin_authenticated(update.message.from_user.id):
        return
    
    channels = db.get_promoted_channels()
    text = "📋 Promoted Channels:\n\n"
    for i, ch in enumerate(channels, 1):
        text += f"{i}. {ch['name']} - {ch['url']}\n"
    await update.message.reply_text(text)

async def del_promosi(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not db.is_admin_authenticated(update.message.from_user.id):
        return
    
    try:
        index = int(context.args[0])
        if db.delete_promoted_channel(index):
            await update.message.reply_text(f"✅ Deleted channel #{index}")
        else:
            await update.message.reply_text("Invalid index!")
    except:
        await update.message.reply_text("Usage: /delpromosi <number>")

async def broadcast_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not db.is_admin_authenticated(update.message.from_user.id):
        return
    
    if update.message.reply_to_message:
        await forward_broadcast(update, context, update.message.reply_to_message)
    else:
        await update.message.reply_text("Sendd broadcast message or reply to a message with /broadcast:")

async def forward_broadcast(update: Update, context: ContextTypes.DEFAULT_TYPE, message):
    users_file = "users.txt"
    if not os.path.exists(users_file):
        await update.message.reply_text("No users found!")
        return
    
    with open(users_file, 'r') as f:
        users = f.read().splitlines()
    
    success = 0
    for user_id in users:
        try:
            await message.copy(chat_id=int(user_id))
            success += 1
        except:
            pass
    
    await update.message.reply_text(f"✅ Broadcast sent to {success} users!")

import os
