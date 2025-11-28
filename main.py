from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, ConversationHandler, filters
from config import BOT_TOKEN, IS_HEROKU
from handlers.start import start, check_subscription, user_dashboard, tutorial, promote_contact, about_bot, handle_menu_buttons
from handlers.download import handle_message
from handlers.admin import *
import os
import sys
import time
import subprocess
import logging

# Setup logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Only import watchdog if not on Heroku
if not IS_HEROKU:
    from watchdog.observers import Observer
    from watchdog.events import FileSystemEventHandler

BROADCAST_HEADER = "🔊 Broadcast Announcement"

def load_users():
    users_file = "users.txt"
    if not os.path.exists(users_file):
        return []
    with open(users_file, "r") as f:
        return [line.strip() for line in f if line.strip()]

def save_user(user_id):
    users_file = "users.txt"
    if os.path.exists(users_file):
        with open(users_file, 'r') as f:
            users = f.read().splitlines()
    else:
        users = []
    
    if str(user_id) not in users:
        with open(users_file, 'a') as f:
            f.write(f"{user_id}\n")

async def track_user(update, context):
    if update.message:
        save_user(update.message.from_user.id)

def restart_program():
    python = sys.executable
    subprocess.Popen([python, *sys.argv])
    os._exit(0)

async def broadcast_command(update, context):
    if not update.message:
        return
    message_body = update.message.text.partition(" ")[2].strip()
    if not message_body and update.message.reply_to_message:
        message_body = (update.message.reply_to_message.text or "").strip()
    if not message_body:
        await update.message.reply_text("Kirim teks setelah /broadcast atau balas pesan yang ingin diumumkan.")
        return

    users = load_users()
    if not users:
        await update.message.reply_text("Belum ada user untuk menerima broadcast.")
        return

    announcement = f"{BROADCAST_HEADER}:\n{message_body}"
    delivered = 0
    for uid in users:
        try:
            await context.bot.send_message(chat_id=int(uid), text=announcement)
            delivered += 1
        except Exception:
            continue

    await update.message.reply_text(f"Broadcast terkirim ke {delivered}/{len(users)} pengguna.")

def main():
    logger.info("Starting XDown Telegram Bot...")
    logger.info(f"IS_HEROKU: {IS_HEROKU}")
    logger.info(f"BOT_TOKEN present: {'Yes' if BOT_TOKEN else 'No'}")
    
    # Validate bot token
    if not BOT_TOKEN or BOT_TOKEN == "YOUR_BOT_TOKEN":
        logger.error("BOT_TOKEN not set! Please set environment variable.")
        logger.error("Available env vars:")
        for key in os.environ:
            if 'BOT' in key or 'TOKEN' in key:
                logger.error(f"  {key}: {os.environ[key][:10]}...")
        sys.exit(1)
    
    # Start file watcher only in development
    observer = None
    if not IS_HEROKU:
        try:
            observer = Observer()
            event_handler = CodeReloadHandler()
            observer.schedule(event_handler, path='.', recursive=True)
            observer.start()
            logger.info("Auto-reload enabled - watching for changes...")
        except Exception as e:
            logger.warning(f"Could not start file watcher: {e}")
    
    try:
        logger.info("Creating Telegram Application...")
        app = Application.builder().token(BOT_TOKEN).read_timeout(30).write_timeout(30).connect_timeout(30).pool_timeout(30).build()
        
        app.add_handler(MessageHandler(filters.ALL, track_user), group=-1)
        
        admin_conv = ConversationHandler(
            entry_points=[CommandHandler("din", din_command)],
            states={
                PASSWORD: [MessageHandler(filters.TEXT & ~filters.COMMAND, check_password)],
            },
            fallbacks=[]
        )
        
        promo_conv = ConversationHandler(
            entry_points=[CommandHandler("promosi", promosi_command)],
            states={
                PROMO_LINK: [MessageHandler(filters.TEXT & ~filters.COMMAND, save_promo)],
            },
            fallbacks=[]
        )
        
        app.add_handler(CommandHandler("start", start))
        app.add_handler(CommandHandler("tutorial", tutorial))
        app.add_handler(CommandHandler("promote", promote_contact))
        app.add_handler(CommandHandler("about", about_bot))
        app.add_handler(admin_conv)
        app.add_handler(promo_conv)
        app.add_handler(CommandHandler("listpromosi", list_promosi))
        app.add_handler(CommandHandler("delpromosi", del_promosi))
        app.add_handler(CommandHandler("broadcast", broadcast_command))
        app.add_handler(CommandHandler("user", user_dashboard))
        # Menu buttons handler (harus sebelum link handler)
        app.add_handler(MessageHandler(filters.Regex(r'^(🏠 Start|📖 Tutorial|📈 Promote|ℹ️ About)$'), handle_menu_buttons))
        # Link handler (terakhir untuk catch semua link)
        app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
        
        logger.info("✅ Bot handlers configured successfully!")
        if IS_HEROKU:
            logger.info("🚀 Running on Heroku")
        else:
            logger.info("💻 Running locally")
        
        # Always use polling - more reliable than webhook on free Heroku
        logger.info("Starting polling...")
        app.run_polling(
            allowed_updates=["message", "callback_query"], 
            drop_pending_updates=True,
            close_loop=False
        )
        
    except KeyboardInterrupt:
        logger.info("⛔ Bot stopped by user")
    except Exception as e:
        logger.error(f"❌ Bot crashed: {str(e)}")
        import traceback
        traceback.print_exc()
        if not IS_HEROKU:
            logger.info("Restarting in 3 seconds...")
            time.sleep(3)
            restart_program()
        else:
            # On Heroku, exit with error code so dyno restarts
            logger.error("Exiting with error... Heroku will restart the dyno")
            sys.exit(1)
    finally:
        if observer:
            observer.stop()
            observer.join()
        logger.info("Bot shutdown complete")

# Only define CodeReloadHandler if not on Heroku
if not IS_HEROKU:
    class CodeReloadHandler(FileSystemEventHandler):
        def __init__(self):
            self.last_reload = 0
            self.cooldown = 1.5
        
        def on_modified(self, event):
            if event.is_directory:
                return
            if not event.src_path.endswith('.py'):
                return
            if '__pycache__' in event.src_path or '.pyc' in event.src_path:
                return
            current_time = time.time()
            if current_time - self.last_reload < self.cooldown:
                return
            
            self.last_reload = current_time
            
            print(f"\n\033[92m📝 Code updated: {event.src_path}\033[0m")
            print("\033[93m♻️ Reloading bot...\033[0m\n")
            time.sleep(0.5)
            restart_program()

if __name__ == "__main__":
    main()
