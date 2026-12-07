import asyncio
import logging
from aiogram import Bot, Dispatcher, F
from aiogram.fsm.storage.memory import MemoryStorage
from apscheduler.schedulers.asyncio import AsyncIOScheduler

from config import BOT_TOKEN
import database as db
import handlers
import admin
from handlers import UserStates  # ⚠️ استيراد حالات المستخدم
from extras import welcome_new_member, send_daily_azkar

logging.basicConfig(level=logging.INFO)
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher(storage=MemoryStorage())
scheduler = AsyncIOScheduler(timezone="Asia/Riyadh")

# ================================================================
# ============ 1) دوال States الإدارة (أولوية عالية) ============
# ================================================================
# هذه تُسجَّل أولاً حتى لا تلتقطها handlers العامة
dp.message.register(admin.process_giveaway_title, F.text, admin.AdminStates.waiting_for_giveaway_title)
dp.message.register(admin.process_giveaway_prize, F.text, admin.AdminStates.waiting_for_giveaway_prize)
dp.message.register(admin.process_vip_price, F.text, admin.AdminStates.waiting_for_vip_price)
dp.message.register(admin.process_channel_link, F.text, admin.AdminStates.waiting_for_channel_link)
dp.message.register(admin.process_auto_msg, F.text, admin.AdminStates.waiting_for_auto_msg)
dp.message.register(admin.process_points_setting, F.text, admin.AdminStates.waiting_for_points_rate)
dp.message.register(admin.process_broadcast, admin.AdminStates.waiting_for_broadcast)

# ================================================================
# ============ 2) دوال States المستخدم (أولوية عالية) ============
# ================================================================
# ⚠️ مهمة جداً: يجب أن تُسجَّل قبل handlers.process_text العامة
dp.message.register(handlers.process_link, F.text, UserStates.waiting_for_ad_link)
dp.message.register(handlers.process_text, F.text, UserStates.waiting_for_ad_text)

# ================================================================
# ============ 3) Handlers عامة للمستخدمين ============
# ================================================================
dp.message.register(handlers.cmd_start, F.text == "/start")
dp.message.register(handlers.show_balance_command, F.text == "/balance")

# ================================================================
# ============ 4) Callbacks للمستخدمين ============
# ================================================================
dp.callback_query.register(handlers.cb_add_ad, F.data == "add_ad")
dp.callback_query.register(handlers.cb_join_giveaway, F.data.startswith("join_giveaway_"))
dp.callback_query.register(handlers.check_subscription_callback, F.data == "check_sub")
dp.callback_query.register(handlers.show_balance, F.data == "show_balance")
dp.callback_query.register(handlers.show_giveaways, F.data == "show_giveaways")

# الدفع
dp.pre_checkout_query.register(handlers.pre_checkout)
dp.message.register(handlers.successful_payment, F.successful_payment)

# ================================================================
# ============ 5) لوحة التحكم — الدخول ============
# ================================================================
dp.message.register(admin.cmd_admin, F.text == "/admin")

# التنقل بين اللوحات
dp.callback_query.register(admin.show_main_panel, F.data == "main_panel")
dp.callback_query.register(admin.show_panel_1, F.data == "panel_1")
dp.callback_query.register(admin.show_panel_2, F.data == "panel_2")
dp.callback_query.register(admin.show_panel_3, F.data == "panel_3")

# ================================================================
# ============ 6) اللوحة الأولى — الأساسية ============
# ================================================================
dp.callback_query.register(admin.pending_groups, F.data == "admin_pending_groups")
dp.callback_query.register(admin.approve_grp, F.data.startswith("app_grp_"))
dp.callback_query.register(admin.reject_grp, F.data.startswith("rej_grp_"))
dp.callback_query.register(admin.pending_ads, F.data == "admin_pending_ads")
dp.callback_query.register(admin.approve_ad, F.data.startswith("app_ad_"))
dp.callback_query.register(admin.reject_ad, F.data.startswith("rej_ad_"))
dp.callback_query.register(admin.show_stats, F.data == "admin_stats")

# ================================================================
# ============ 7) اللوحة الثانية — التجارية ============
# ================================================================
dp.callback_query.register(admin.vip_packages, F.data == "admin_vip_packages")
dp.callback_query.register(admin.set_vip_price, F.data.startswith("edit_vip_"))
dp.callback_query.register(admin.required_channels, F.data == "admin_required_channels")
dp.callback_query.register(admin.add_channel_start, F.data == "add_channel")
dp.callback_query.register(admin.delete_channel, F.data.startswith("del_ch_"))
dp.callback_query.register(admin.create_giveaway_start, F.data == "admin_create_giveaway")
dp.callback_query.register(admin.broadcast_start, F.data == "admin_broadcast")

# ================================================================
# ============ 8) اللوحة الثالثة — التحكم ============
# ================================================================
dp.callback_query.register(admin.spam_settings, F.data == "admin_spam_settings")
dp.callback_query.register(admin.spam_toggle, F.data == "spam_toggle")
dp.callback_query.register(admin.auto_messages, F.data == "admin_auto_messages")
dp.callback_query.register(admin.edit_auto_msg, F.data.startswith("edit_msg_"))
dp.callback_query.register(admin.points_settings, F.data == "admin_points_settings")
dp.callback_query.register(admin.edit_points_rate, F.data == "edit_points_rate")
dp.callback_query.register(admin.edit_commission, F.data == "edit_commission")

# ================================================================
# ============ 9) ميزات إضافية ============
# ================================================================
dp.message.register(welcome_new_member, lambda msg: bool(msg.new_chat_members))

# ================================================================
# ============ التشغيل ============
# ================================================================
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
