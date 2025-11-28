from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, ConversationHandler, filters
from config import BOT_TOKEN, IS_HEROKU
from handlers.start import start, check_subscription
from handlers.download import handle_message
from handlers.admin import *
import os
import sys
import time
import subprocess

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
    # Start file watcher only in development
    observer = None
    if not IS_HEROKU:
        try:
            observer = Observer()
            event_handler = CodeReloadHandler()
            observer.schedule(event_handler, path='.', recursive=True)
            observer.start()
            print("\033[96m🔄 Auto-reload enabled - watching for changes...\033[0m")
        except Exception as e:
            print(f"Warning: Could not start file watcher: {e}")
    
    try:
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
        app.add_handler(admin_conv)
        app.add_handler(promo_conv)
        app.add_handler(CommandHandler("listpromosi", list_promosi))
        app.add_handler(CommandHandler("delpromosi", del_promosi))
        app.add_handler(CommandHandler("broadcast", broadcast_command))
        app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
        
        print("\033[92m✅ Bot started successfully!\033[0m")
        if IS_HEROKU:
            print("🚀 Running on Heroku")
        
        # Use webhook on Heroku, polling in development
        if IS_HEROKU:
            port = int(os.environ.get('PORT', 8443))
            app.run_webhook(
                listen='0.0.0.0',
                port=port,
                url_path=BOT_TOKEN,
                webhook_url=f"https://{os.environ.get('HEROKU_APP_NAME')}.herokuapp.com/{BOT_TOKEN}"
            )
        else:
            app.run_polling()
        
    except KeyboardInterrupt:
        print("\n\033[93m⛔ Bot stopped by user\033[0m")
    except Exception as e:
        print(f"\033[91m❌ Bot crashed: {str(e)}\033[0m")
        if not IS_HEROKU:
            time.sleep(1)
            restart_program()
        else:
            # On Heroku, let the dyno restart
            sys.exit(1)
    finally:
        if observer:
            observer.stop()
            observer.join()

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
