import asyncio
import os
import logging
import random
from flask import Flask
from threading import Thread
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, ContextTypes, MessageHandler, filters, CallbackQueryHandler
from telegram.error import RetryAfter, TelegramError

# --- FLASK FOR RENDER 24/7 ---
app = Flask('')
@app.route('/')
def home(): return "Bot is Running"
def run(): app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 8080)))

# --- CONFIGURATION ---
OWNER_ID = 8708136512
AUTH_USERS = set([OWNER_ID]) 

BOT_TOKENS = [
    "8780347145:AAHE-AJoXzvOwDVPcIqgYJiZd8Nyp6bmNnM", "8403315875:AAF_J0dTmTTz7d4CaFJ2AP-Xzz_EyCQRsnI",
    "8756884113:AAFwFuyDKjFJEQQdh2aChxG8QYfIrFzpozY", "8742553615:AAFb3NuCKF47JTuHurU9NqHv6NeljNRUkoE",
    "8689032338:AAGCiPDKxFUlx_tZLhkZmDY-biKh0xVhZgc", "8714216902:AAGqGCUAdRHLbHKl2o3xQQuTzl4O2WhgPY8",
    "8756347830:AAFaNNg6zGJsjiYKdAiqWCaabLT5bWHoz4o", "8771382929:AAGHu7LawLH2oguAPMgJPMJWNHImIXB5TKs",
    "8689795100:AAFOgUr1rdieoxLC16HpxrzoUaQQtevi26o", "8000836214:AAGp-oW_mX6WKFdSl3pjlKS4m9mEJorncNo",
    "8753833428:AAGP8-7m8-WvS3EQ8BzWfAhZw1SH06kbpc4", "8700534598:AAFB4udIFFyCFX0wngfR9M9ZfO-pBqN7n8"
]

# --- MESSAGES ---
NC_MESSAGES = ["Tᴇʀɪ Mᴀᴀ Kɪ Cʜᴜᴛ 🤡", "Sᴀʟᴇ Hɪᴊᴅᴇ {target} 👋", "Mᴀᴀ Cʜᴜᴅᴀ Lᴇ Bᴇᴛᴇ 🔥", "Cʜᴜᴛ Mᴀʀɪ Kᴇ {target} ⚡"]
SPAM_MESSAGES = ["[TARGET] ki maa chudke pagal 🤤", "{target} Cᴜᴅ Cᴜᴅ Cᴜᴅ -!🩴", "Lᴇ {target} Tᴇʀɪ Mᴀᴀ Kɪ Cʜᴜᴛ Mᴇ Tᴀʟᴡᴀʀ ⚔️"]

active_tasks = {}

class HybridMultiBot:
    def __init__(self, bot_num):
        self.bot_num = bot_num

    async def is_auth(self, user_id):
        return user_id in AUTH_USERS

    async def main_menu(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Interactive Menu showing all commands"""
        if not await self.is_auth(update.effective_user.id): return
        
        text = (
            "🔥 **HYBRID SYSTEM COMMAND CENTER** 🔥\n\n"
            "**RAID COMMANDS:**\n"
            "• `/nc <name>` - Non-Stop Abuse\n"
            "• `/spam <name>` - High Speed Spam\n"
            "• `/swipe <name>` - Ultra Flow Attack\n"
            "• `/slide <name>` - Slide Reply Style\n\n"
            "**ADMIN TOOLS:**\n"
            "• `/admin` - Promote all bots to Admin\n"
            "• `/adduser` - Add user (via Reply)\n"
            "• `/stop` - Kill all active attacks\n"
        )
        keyboard = [
            [InlineKeyboardButton("🚀 START NC", callback_data='nc_help'), InlineKeyboardButton("🔥 START SPAM", callback_data='spam_help')],
            [InlineKeyboardButton("🛑 STOP ALL", callback_data='stop_all')],
            [InlineKeyboardButton("👤 OWNER", url=f"tg://user?id={OWNER_ID}")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        await update.message.reply_text(text, reply_markup=reply_markup, parse_mode='Markdown')

    async def add_user(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        if update.effective_user.id != OWNER_ID: return
        if update.message.reply_to_message:
            new_id = update.message.reply_to_message.from_user.id
            AUTH_USERS.add(new_id)
            await update.message.reply_text(f"✅ User {new_id} added to authorized list.")
        else:
            await update.message.reply_text("Reply to a user to add them.")

    async def mass_admin(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        if not await self.is_auth(update.effective_user.id): return
        chat_id = update.effective_chat.id
        try:
            await context.bot.promote_chat_member(
                chat_id=chat_id, user_id=OWNER_ID,
                can_manage_chat=True, can_post_messages=True, can_delete_messages=True,
                can_restrict_members=True, can_promote_members=True, can_invite_users=True
            )
            await update.message.reply_text(f"✅ Bot {self.bot_num} is setting up admin permissions...")
        except: pass

    # --- RAID LOGIC ---
    async def raid_loop(self, chat_id, target, context, mode):
        while active_tasks.get(chat_id) == mode:
            try:
                pool = NC_MESSAGES if mode in ['nc', 'swipe'] else SPAM_MESSAGES
                msg = random.choice(pool).replace("[TARGET]", target).format(target=target)
                await context.bot.send_message(chat_id, msg)
                # Speeds: Swipe is fastest, NC/Spam standard, Slide has varied delay
                delay = 0.15 if mode == 'swipe' else 0.3
                await asyncio.sleep(delay)
            except RetryAfter as e: await asyncio.sleep(e.retry_after)
            except: await asyncio.sleep(1)

    async def handle_raid(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        if not await self.is_auth(update.effective_user.id) or not context.args: return
        mode = update.message.text.split()[0][1:] # Get 'nc', 'spam', 'swipe', or 'slide'
        chat_id, target = update.effective_chat.id, " ".join(context.args)
        active_tasks[chat_id] = mode
        asyncio.create_task(self.raid_loop(chat_id, target, context, mode))
        await update.message.reply_text(f"⚔️ **{mode.upper()} Attack Launched on {target}!**")

    async def stop_all(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        if not await self.is_auth(update.effective_user.id): return
        active_tasks[update.effective_chat.id] = None
        await update.message.reply_text("🛑 **All attacks paused.**")

async def run_bot(token, num):
    bot = HybridMultiBot(num)
    app = Application.builder().token(token).build()
    
    app.add_handler(CommandHandler(["start", "menu"], bot.main_menu))
    app.add_handler(CommandHandler("admin", bot.mass_admin))
    app.add_handler(CommandHandler("adduser", bot.add_user))
    app.add_handler(CommandHandler(["nc", "spam", "swipe", "slide"], bot.handle_raid))
    app.add_handler(CommandHandler("stop", bot.stop_all))
    
    await app.initialize()
    await app.start()
    await app.updater.start_polling()
    while True: await asyncio.sleep(3600)

async def main():
    Thread(target=run).start() # Keep alive for Render
    print(f"System starting with {len(BOT_TOKENS)} bots...")
    tasks = [run_bot(t, i+1) for i, t in enumerate(BOT_TOKENS)]
    await asyncio.gather(*tasks)

if __name__ == "__main__":
    asyncio.run(main())
