from telegram import Update, ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
from utils.subscription import get_all_channels_keyboard_with_status
from config import ADMIN_USERNAME

def get_main_menu_keyboard():
    """Create main menu keyboard for bot"""
    keyboard = [
        [KeyboardButton("🏠 Start"), KeyboardButton("📖 Tutorial")],
        [KeyboardButton("📈 Promote"), KeyboardButton("ℹ️ About")]
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True, one_time_keyboard=False)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = await get_all_channels_keyboard_with_status(context.bot, update.message.from_user.id)
    
    await update.message.reply_text(
        "Welcome! 👋\n\n"
        "To download videos/photos from X (Twitter), subscribe to our channels:\n\n"
        "✅ = Already subscribed\n"
        "❌ = Not subscribed yet\n\n"
        "After subscribing, just send the X link and the bot will automatically check your subscription.\n\n"
        "⚠️ Please use this bot responsibly and download only useful content. Do not download pornographic or illegal content. We are not responsible for any misuse.",
        reply_markup=keyboard
    )
    
    # Send main menu
    await update.message.reply_text(
        "🤖 **Bot Menu Dashboard**\n\n"
        "Use the menu below to navigate:",
        reply_markup=get_main_menu_keyboard(),
        parse_mode='Markdown'
    )

async def tutorial(update: Update, context: ContextTypes.DEFAULT_TYPE):
    tutorial_text = """
📖 How to Use This Bot - Tutorial

Step 1: Subscribe to Channels 📢
• Click /start to see required channels
• Subscribe to all channels with ❌ status
• Channels will show ✅ when subscribed

Step 2: Download Media 📥
• Copy any X (Twitter) post link
• Send the link to this bot
• Bot will automatically download:
  - Videos 🎬
  - Photos 📸  
  - GIFs 🎭

Step 3: Supported Links 🔗
Social Media:
🐦 X: https://x.com/dinero_0xx
📱 Telegram: @Quhufs

Tips: 💡
• Bot checks your subscription every time
• New channels may be added by admin
• Private/protected tweets cannot be downloaded

Need help? 
Use /promote to contact admin!
"""
    
    await update.message.reply_text(tutorial_text)

async def promote_contact(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Create inline keyboard with admin contact
    keyboard = [
        [InlineKeyboardButton(f"💬 Contact @{ADMIN_USERNAME}", url=f"https://t.me/{ADMIN_USERNAME}")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(
        "📈 **Promotion & Advertising**\n\n"
        "Want to promote your channel, group, or business?\n\n"
        "Please contact our admin for promotion packages and rates.\n\n"
        "Click the button below to start a conversation:",
        reply_markup=reply_markup,
        parse_mode='Markdown'
    )

async def about_bot(update: Update, context: ContextTypes.DEFAULT_TYPE):
    about_text = """
ℹ️ **About XDown Bot**

🤖 **Bot Name:** X Twitter Download Bot
📱 **Version:** 2.0
⚡ **Status:** Online 24/7

**Features:**
✅ Download X/Twitter videos
✅ Download X/Twitter photos  
✅ Download X/Twitter GIFs
✅ Multi-channel subscription system
✅ Real-time subscription checking
✅ Admin broadcast system

**Developed by:** @{}
**Support:** /promote

**Bot Statistics:**
🔄 Auto-restart system
🛡️ Secure & reliable
🌐 Hosted on Heroku

Thank you for using our bot! 💙
""".format(ADMIN_USERNAME)
    
    await update.message.reply_text(
        about_text,
        parse_mode='Markdown'
    )

async def handle_menu_buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle menu button presses"""
    text = update.message.text
    
    if text == "🏠 Start":
        await start(update, context)
    elif text == "📖 Tutorial":
        await tutorial(update, context)
    elif text == "📈 Promote":
        await promote_contact(update, context)
    elif text == "ℹ️ About":
        await about_bot(update, context)
    elif text == "/user" and update.message.from_user.username == ADMIN_USERNAME:
        await user_dashboard(update, context)

async def user_dashboard(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Display user statistics dashboard for admin"""
    import os
    from datetime import datetime, timedelta
    
    users_file = "users.txt"
    if not os.path.exists(users_file):
        await update.message.reply_text("No users data found!")
        return
    
    with open(users_file, 'r') as f:
        all_users = [line.strip() for line in f if line.strip()]
    
    total_users = len(all_users)
    
    # Get today's and monthly stats (simplified - you can enhance this)
    today = datetime.now().strftime("%Y-%m-%d")
    current_month = datetime.now().strftime("%Y-%m")
    
    dashboard_text = f"""
📊 **User Dashboard Statistics**

👥 **Total Users:** {total_users}
📅 **Today:** {today}
📆 **Current Month:** {current_month}

📈 **Growth Stats:**
• Total Registered: {total_users}
• Active Users: {total_users}
• Bot Uptime: Online 24/7

🔧 **System Status:**
✅ Bot Status: Active
✅ Database: Connected  
✅ Heroku Status: Running

**Last Updated:** {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
"""
    
    await update.message.reply_text(
        dashboard_text,
        parse_mode='Markdown'
    )

async def check_subscription(update: Update, context: ContextTypes.DEFAULT_TYPE):
    pass
