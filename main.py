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
dp.message.register(handlers.cmd_start)
dp.message.register(handlers.process_link)
dp.message.register(handlers.process_text)

# ================== ربط أزرار (Callbacks) ==================
dp.callback_query.register(handlers.cb_add_ad)
dp.callback_query.register(handlers.cb_join_giveaway)
dp.pre_checkout_query.register(handlers.pre_checkout)
dp.message.register(handlers.successful_payment)

# ================== ربط لوحة التحكم ==================
dp.message.register(admin.cmd_admin)

# ✅ Callbacks مع الفلاتر الصحيحة
dp.callback_query.register(admin.pending_groups, F.data == "admin_pending_groups")
dp.callback_query.register(admin.approve_grp, F.data.startswith("app_grp_"))
dp.callback_query.register(admin.create_giveaway_start, F.data == "admin_create_giveaway")

# ✅ رسائل مع الفلاتر الصحيحة (حالات FSM)
dp.message.register(
    admin.process_giveaway_title,
    F.text,
    admin.AdminStates.waiting_for_giveaway_title
)
dp.message.register(
    admin.process_giveaway_prize,
    F.text,
    admin.AdminStates.waiting_for_giveaway_prize
)

# ================== ربط الميزات الإضافية ==================
# ✅ تم إصلاح الفلتر — نستخدم lambda بدلاً من F.new_chat_members
dp.message.register(
    welcome_new_member,
    lambda msg: bool(msg.new_chat_members)
)

async def main():
    await db.init_db()

    scheduler.add_job(
        send_daily_azkar,
        'cron',
        hour=6,
        minute=0,
        args=[bot, -1001234567890]
    )
    scheduler.start()

    print("✅ بوت النسر يعمل بكامل قوته الآن...")
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
