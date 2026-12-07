import asyncio
import logging
from datetime import datetime
from aiogram import Bot, Dispatcher, types, F
from aiogram.fsm.storage.memory import MemoryStorage
from apscheduler.schedulers.asyncio import AsyncIOScheduler

from config import BOT_TOKEN
import database as db
import handlers
import admin
from extras import welcome_new_member, send_daily_azkar

logging.basicConfig(level=logging.INFO)
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher(storage=MemoryStorage())
scheduler = AsyncIOScheduler(timezone="Asia/Riyadh")

# ================== ربط أوامر المستخدمين ==================
dp.message.register(handlers.cmd_start, F.text == "/start")
dp.message.register(handlers.process_link, F.text.startswith("https://t.me/"))
dp.message.register(handlers.process_text, F.text) 

# ================== ربط أزرار (Callbacks) ==================
dp.callback_query.register(handlers.cb_add_ad, F.data == "add_new_ad")
dp.callback_query.register(handlers.cb_join_giveaway, F.data == "join_giveaway")
dp.pre_checkout_query.register(handlers.pre_checkout)
dp.message.register(handlers.successful_payment, F.successful_payment)

# ================== ربط لوحة التحكم ==================
dp.message.register(admin.cmd_admin, F.text == "/admin")
dp.callback_query.register(admin.pending_groups, F.data == "admin_pending_groups")
dp.callback_query.register(admin.approve_grp, F.data.startswith("app_grp_"))
dp.callback_query.register(admin.create_giveaway_start, F.data == "admin_create_giveaway")
dp.message.register(admin.process_giveaway_title, F.text)
dp.message.register(admin.process_giveaway_prize, F.text)

# ================== ربط الميزات الإضافية ==================
dp.message.register(welcome_new_member, F.new_chat_members)

async def main():
    await db.init_db()
    
    # جدولة المهام (مثال: إرسال الأذكار كل يوم)
    scheduler.add_job(send_daily_azkar, 'cron', hour=6, minute=0, args=[bot, -1001234567890]) # استبدل بالآيدي الحقيقي
    scheduler.start()
    
    print("✅ بوت النسر يعمل بكامل قوته الآن...")
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
