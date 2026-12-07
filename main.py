import asyncio
import logging
from aiogram import Bot, Dispatcher, F
from aiogram.fsm.storage.memory import MemoryStorage
from apscheduler.schedulers.asyncio import AsyncIOScheduler

from config import BOT_TOKEN
import database as db
import handlers
import admin
from handlers import UserStates
from extras import welcome_new_member, send_daily_azkar

logging.basicConfig(level=logging.INFO)
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher(storage=MemoryStorage())
scheduler = AsyncIOScheduler(timezone="Asia/Riyadh")

# ================================================================
# ============ 1) الأوامر المباشرة (أولوية قصوى) ============
# ================================================================
dp.message.register(handlers.cmd_start, F.text == "/start")
dp.message.register(handlers.show_balance_command, F.text == "/balance")
dp.message.register(admin.cmd_admin, F.text == "/admin")

# ================================================================
# ============ 2) States الإدارة (أولوية عالية) ============
# ================================================================
# States الفعاليات
dp.message.register(admin.process_giveaway_title, F.text, admin.AdminStates.waiting_for_giveaway_title)
dp.message.register(admin.process_giveaway_prize, F.text, admin.AdminStates.waiting_for_giveaway_prize)

# States VIP والقنوات
dp.message.register(admin.process_vip_price, F.text, admin.AdminStates.waiting_for_vip_price)
dp.message.register(admin.process_channel_link, F.text, admin.AdminStates.waiting_for_channel_link)

# States الرسائل والنقاط
dp.message.register(admin.process_auto_msg, F.text, admin.AdminStates.waiting_for_auto_msg)
dp.message.register(admin.process_points_setting, F.text, admin.AdminStates.waiting_for_points_rate)

# States البث اليدوي
dp.message.register(admin.process_broadcast, admin.AdminStates.waiting_for_broadcast)

# 🆕 States جدولة البث
dp.message.register(admin.process_broadcast_time, F.text, admin.AdminStates.waiting_for_broadcast_time)

# ================================================================
# ============ 3) States المستخدم ============
# ================================================================
dp.message.register(handlers.process_link, F.text, UserStates.waiting_for_ad_link)
dp.message.register(handlers.process_text, F.text, UserStates.waiting_for_ad_text)

# 🆕 States إضافة مجموعة/قناة
dp.message.register(handlers.process_group_link, F.text, UserStates.waiting_for_group_link)

# ================================================================
# ============ 4) Callbacks المستخدم ============
# ================================================================

# ✅ handler جديد لزر الرجوع main_menu
dp.callback_query.register(handlers.show_main_menu, F.data == "main_menu")

# إضافة إعلان
dp.callback_query.register(handlers.cb_add_ad, F.data == "add_ad")

# 🆕 إضافة مجموعة/قناة
dp.callback_query.register(handlers.cb_add_group, F.data == "add_group")
dp.callback_query.register(handlers.cancel_group, F.data == "cancel_group")

# السحوبات
dp.callback_query.register(handlers.cb_join_giveaway, F.data.startswith("join_giveaway_"))
dp.callback_query.register(handlers.show_giveaways, F.data == "show_giveaways")

# التحقق من الاشتراك
dp.callback_query.register(handlers.check_subscription_callback, F.data == "check_sub")

# الرصيد
dp.callback_query.register(handlers.show_balance, F.data == "show_balance")

# 🆕 دعوة الأصدقاء
dp.callback_query.register(handlers.invite_friends, F.data == "invite_friends")

# 🆕 المهام اليومية
dp.callback_query.register(handlers.daily_quests, F.data == "daily_quests")
dp.callback_query.register(handlers.complete_quest_handler, F.data.startswith("complete_quest_"))

# 🆕 الأوسمة
dp.callback_query.register(handlers.my_badge, F.data == "my_badge")

# الدفع
dp.pre_checkout_query.register(handlers.pre_checkout)
dp.message.register(handlers.successful_payment, F.successful_payment)

# ================================================================
# ============ 5) التنقل بين اللوحات ============
# ================================================================
dp.callback_query.register(admin.show_main_panel, F.data == "main_panel")
dp.callback_query.register(admin.show_panel_1, F.data == "panel_1")
dp.callback_query.register(admin.show_panel_2, F.data == "panel_2")
dp.callback_query.register(admin.show_panel_3, F.data == "panel_3")

# 🆕 اللوحة الرابعة
dp.callback_query.register(admin.show_panel_4, F.data == "panel_4")

# ================================================================
# ============ 6) اللوحة الأولى — الإدارة الأساسية ============
# ================================================================
# طلبات المجموعات
dp.callback_query.register(admin.pending_groups, F.data == "admin_pending_groups")
dp.callback_query.register(admin.approve_grp, F.data.startswith("app_grp_"))
dp.callback_query.register(admin.reject_grp, F.data.startswith("rej_grp_"))

# طلبات الإعلانات
dp.callback_query.register(admin.pending_ads, F.data == "admin_pending_ads")
dp.callback_query.register(admin.approve_ad, F.data.startswith("app_ad_"))
dp.callback_query.register(admin.reject_ad, F.data.startswith("rej_ad_"))

# 🆕 جدولة البث
dp.callback_query.register(admin.schedule_ad, F.data.startswith("schedule_ad_"))
dp.callback_query.register(admin.schedule_time_selected, F.data.startswith("sch_time_"))
dp.callback_query.register(admin.schedule_target_selected, F.data.startswith("sch_target_"))

# 🆕 البث الفوري
dp.callback_query.register(admin.broadcast_now, F.data.startswith("broadcast_now_"))

# الإحصائيات
dp.callback_query.register(admin.show_stats, F.data == "admin_stats")

# ================================================================
# ============ 7) اللوحة الثانية — الميزات التجارية ============
# ================================================================
dp.callback_query.register(admin.vip_packages, F.data == "admin_vip_packages")
dp.callback_query.register(admin.set_vip_price, F.data.startswith("edit_vip_"))
dp.callback_query.register(admin.required_channels, F.data == "admin_required_channels")
dp.callback_query.register(admin.add_channel_start, F.data == "add_channel")
dp.callback_query.register(admin.delete_channel, F.data.startswith("del_ch_"))
dp.callback_query.register(admin.create_giveaway_start, F.data == "admin_create_giveaway")
dp.callback_query.register(admin.broadcast_start, F.data == "admin_broadcast")

# ================================================================
# ============ 8) اللوحة الثالثة — التحكم بالميزات ============
# ================================================================
dp.callback_query.register(admin.spam_settings, F.data == "admin_spam_settings")
dp.callback_query.register(admin.spam_toggle, F.data == "spam_toggle")
dp.callback_query.register(admin.auto_messages, F.data == "admin_auto_messages")
dp.callback_query.register(admin.edit_auto_msg, F.data.startswith("edit_msg_"))
dp.callback_query.register(admin.points_settings, F.data == "admin_points_settings")
dp.callback_query.register(admin.edit_points_rate, F.data == "edit_points_rate")
dp.callback_query.register(admin.edit_commission, F.data == "edit_commission")

# 🆕 الحد اليومي للنقاط
dp.callback_query.register(admin.edit_daily_limit, F.data == "edit_daily_limit")

# ================================================================
# ============ 9) اللوحة الرابعة — النقاط والدفع (جديدة!) ============
# ================================================================
# إحصائيات النقاط
dp.callback_query.register(admin.points_stats, F.data == "points_stats")
dp.callback_query.register(admin.top_users, F.data == "top_users")

# نظام الإحالة
dp.callback_query.register(admin.referral_stats, F.data == "referral_stats")

# إعدادات الدفع
dp.callback_query.register(admin.payment_settings_panel, F.data == "payment_settings")
dp.callback_query.register(admin.toggle_payment, F.data == "toggle_payment")
dp.callback_query.register(admin.toggle_stars, F.data == "toggle_stars")
dp.callback_query.register(admin.toggle_bank, F.data == "toggle_bank")

# طلبات الدفع
dp.callback_query.register(admin.pending_payment_orders, F.data == "pending_payments")
dp.callback_query.register(admin.approve_payment, F.data.startswith("approve_pay_"))
dp.callback_query.register(admin.reject_payment, F.data.startswith("reject_pay_"))

# ================================================================
# ============ 10) ميزات إضافية ============
# ================================================================
dp.message.register(welcome_new_member, lambda msg: bool(msg.new_chat_members))

# ================================================================
# ============ 11) جدولة البث التلقائي (مهمة دورية) ============
# ================================================================
async def check_scheduled_broadcasts():
    """فحص البث المجدول وتنفيذه تلقائياً"""
    pending = await db.get_pending_broadcasts()
    
    for broadcast in pending:
        broadcast_id = broadcast[0]
        ad_id = broadcast[1]
        target_type = broadcast[3]
        
        # جلب نص الإعلان
        ad = await db.get_ad_by_id(ad_id)
        if not ad:
            await db.update_broadcast_status(broadcast_id, "failed")
            continue
        
        ad_text = ad['text']
        
        # جلب الشاتات المستهدفة
        chats = await db.get_approved_chats(target_type if target_type != 'all' else None)
        
        if not chats:
            await db.update_broadcast_status(broadcast_id, "completed")
            continue
        
        sent = 0
        failed = 0
        
        for chat_id, title, chat_type in chats:
            try:
                await bot.send_message(chat_id, ad_text, parse_mode="HTML")
                await db.add_broadcast_log(ad_id, chat_id, chat_type, title, "sent")
                sent += 1
            except Exception:
                await db.add_broadcast_log(ad_id, chat_id, chat_type, title, "failed")
                failed += 1
        
        # تحديث حالة البث
        await db.update_broadcast_status(broadcast_id, "completed", sent, failed)
        await db.update_ad_status(ad_id, 1)  # منشور
        
        print(f"✅ تم بث الإعلان #{ad_id}: نجح={sent}, فشل={failed}")

# إضافة المهمة الدورية (كل 5 دقائق)
scheduler.add_job(check_scheduled_broadcasts, 'interval', minutes=5)

# ================================================================
# ============ التشغيل ============
# ================================================================
async def main():
    await db.init_db()
    
    # مهمة الأذكار اليومية
    scheduler.add_job(
        send_daily_azkar,
        'cron',
        hour=6,
        minute=0,
        args=[bot, -1001234567890]
    )
    
    # 🆕 مهمة إعادة تعيين النقاط اليومية (كل يوم الساعة 00:00)
    scheduler.add_job(
        db.reset_daily_points,
        'cron',
        hour=0,
        minute=0
    )
    
    scheduler.start()
    
    print("✅ بوت النسر يعمل بكامل قوته الآن...")
    print("📊 نظام النقاط: مفعّل")
    print("💳 نظام الدفع: جاهز للتفعيل من لوحة التحكم")
    print("⏰ جدولة البث: تعمل كل 5 دقائق")
    
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
