import asyncio
import time
import random
from datetime import datetime
from aiogram import types, F, Bot
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton, LabeledPrice, PreCheckoutQuery
from aiogram.filters import Command

import database as db
import keyboards as kb
from config import BOT_TOKEN, ADMIN_ID, PAYMENT_TOKEN

# ================== حالات المستخدم ==================
class UserStates(StatesGroup):
    waiting_for_ad_link = State()
    waiting_for_ad_text = State()

# ================== قاموس حماية السبام ==================
spam_tracker = {}  # {user_id: [timestamps]}

# ================== التحقق من الاشتراك الإجباري ==================
async def check_subscription(user_id: int, bot: Bot) -> bool:
    """التحقق من اشتراك المستخدم في القنوات الإجبارية"""
    channels = await db.get_force_channels()
    if not channels:
        return True
    
    for channel_id, channel_link in channels:
        try:
            member = await bot.get_chat_member(channel_id, user_id)
            if member.status in ("left", "kicked"):
                return False
        except Exception:
            return False
    return True

async def send_subscription_message(message: Message):
    """إرسال رسالة تطلب الاشتراك في القنوات"""
    channels = await db.get_force_channels()
    if not channels:
        return
    
    buttons = []
    for ch_id, ch_link in channels:
        buttons.append([InlineKeyboardButton(text="📢 اشترك", url=ch_link)])
    buttons.append([InlineKeyboardButton(text="✅ اشتركت، تحقق", callback_data="check_sub")])
    
    await message.answer(
        "⚠️ يجب الاشتراك في القنوات التالية لاستخدام البوت:\n\n" +
        "\n".join([f"• {link}" for _, link in channels]),
        reply_markup=InlineKeyboardMarkup(inline_keyboard=buttons)
    )

# ================== حماية السبام ==================
def check_spam(user_id: int) -> bool:
    """فحص السبام - إرجاع True إذا مسموح، False إذا سبام"""
    now = time.time()
    if user_id not in spam_tracker:
        spam_tracker[user_id] = []
    
    # حذف الرسائل القديمة (أكثر من 10 ثوانٍ)
    spam_tracker[user_id] = [t for t in spam_tracker[user_id] if now - t < 10]
    
    # إذا أكثر من 5 رسائل في 10 ثوانٍ = سبام
    if len(spam_tracker[user_id]) >= 5:
        return False
    
    spam_tracker[user_id].append(now)
    return True

# ================== /start ==================
async def cmd_start(message: Message):
    """أمر البداية"""
    user_id = message.from_user.id
    
    # تسجيل المستخدم في قاعدة البيانات
    await db.get_user(user_id)
    
    # التحقق من الاشتراك الإجباري
    bot = message.bot
    if not await check_subscription(user_id, bot):
        await send_subscription_message(message)
        return
    
    # حماية السبام
    spam_protected = await db.get_setting("spam_protection", 1)
    if spam_protected and not check_spam(user_id):
        await message.answer("⚠️ تم إيقافك مؤقتاً بسبب الإرسال السريع. انتظر 10 ثوانٍ.")
        return
    
    # الحصول على بيانات المستخدم
    balance, is_vip, points = await db.get_user(user_id)
    
    # رسالة الترحيب
    welcome_msg = await db.get_auto_message("welcome") or "أهلاً بك في بوت النسر! 🦅"
    
    text = (
        f"{welcome_msg}\n\n"
        f"👤 المستخدم: {message.from_user.first_name}\n"
        f"💰 الرصيد: {balance} ريال\n"
        f"⭐ النقاط: {points}\n"
        f"👑 VIP: {'نعم ✅' if is_vip else 'لا ❌'}\n\n"
        f"📋 اختر من القائمة:"
    )
    
    await message.answer(text, reply_markup=kb.main_user_keyboard())

# ================== معالجة الرابط (إضافة إعلان) ==================
async def process_link(message: Message, state: FSMContext):
    """عند إرسال رابط المجموعة"""
    user_id = message.from_user.id
    
    # التحقق من الاشتراك
    if not await check_subscription(user_id, message.bot):
        await send_subscription_message(message)
        return
    
    # فحص السبام
    spam_protected = await db.get_setting("spam_protection", 1)
    if spam_protected and not check_spam(user_id):
        await message.answer("⚠️ تم إيقافك مؤقتاً بسبب الإرسال السريع.")
        return
    
    text = message.text.strip()
    
    # التحقق من أنه رابط تليجرام
    if not text.startswith("https://t.me/") and not text.startswith("@"):
        await message.answer("❌ الرجاء إرسال رابط مجموعة صحيح (يبدأ بـ https://t.me/ أو @)")
        return
    
    # حفظ الرابط والانتقال لمرحلة النص
    await state.update_data(group_link=text)
    await message.answer("📝 الآن أرسل نص الإعلان:")
    await state.set_state(UserStates.waiting_for_ad_text)

# ================== معالجة نص الإعلان ==================
async def process_text(message: Message, state: FSMContext):
    """معالجة النص العادي أو نص الإعلان"""
    user_id = message.from_user.id
    current_state = await state.get_state()
    
    # إذا في حالة انتظار نص الإعلان
    if current_state == UserStates.waiting_for_ad_text:
        data = await state.get_data()
        group_link = data.get("group_link")
        ad_text = message.text
        
        # إضافة الإعلان لقاعدة البيانات
        ad_id = await db.add_ad(user_id, group_link, ad_text)
        
        # رسالة تأكيد
        confirm_msg = await db.get_auto_message("ad_submitted") or "تم استلام إعلانك وسيتم مراجعته قريباً ✅"
        await message.answer(f"{confirm_msg}\n\n🆔 رقم الإعلان: {ad_id}")
        
        # إضافة نقاط للمستخدم
        points_rate = await db.get_setting("points_rate", 10)
        await db.add_points(user_id, points_rate)
        
        await state.clear()
        return
    
    # نص عادي - رد افتراضي
    await message.answer(
        "🤖 لا أفهم هذا الأمر. استخدم /start لعرض القائمة الرئيسية."
    )

# ================== إضافة إعلان (Callback) ==================
async def cb_add_ad(call: CallbackQuery, state: FSMContext):
    """بدء عملية إضافة إعلان"""
    user_id = call.from_user.id
    
    # التحقق من الاشتراك
    if not await check_subscription(user_id, call.bot):
        await send_subscription_message(call.message)
        await call.answer()
        return
    
    await call.message.answer(
        "📢 لإضافة إعلان:\n\n"
        "1️⃣ أرسل رابط المجموعة (مثل: https://t.me/example)\n"
        "2️⃣ ثم أرسل نص الإعلان\n\n"
        "⚠️ كل إعلان = 10 نقاط مكافأة ⭐"
    )
    await state.set_state(UserStates.waiting_for_ad_link)
    await call.answer()

# ================== المشاركة في السحب ==================
async def cb_join_giveaway(call: CallbackQuery):
    """المشاركة في فعالية/سحب"""
    user_id = call.from_user.id
    giveaway_id = int(call.data.split("_")[2])
    
    # التحقق من الاشتراك
    if not await check_subscription(user_id, call.bot):
        await send_subscription_message(call.message)
        await call.answer()
        return
    
    # محاولة الانضمام
    success = await db.join_giveaway(giveaway_id, user_id)
    
    if success:
        await call.message.answer("✅ تم تسجيلك في السحب بنجاح! حظاً موفقاً 🎉")
    else:
        await call.message.answer("⚠️ أنت مسجل بالفعل في هذا السحب.")
    
    await call.answer()

# ================== التحقق من الاشتراك ==================
async def check_subscription_callback(call: CallbackQuery):
    """بعد ضغط المستخدم على 'تحقق'"""
    user_id = call.from_user.id
    
    if await check_subscription(user_id, call.bot):
        await call.message.delete()
        await call.message.answer("✅ تم التحقق! يمكنك الآن استخدام البوت.")
        # إعادة عرض القائمة الرئيسية
        balance, is_vip, points = await db.get_user(user_id)
        await call.message.answer(
            f"💰 الرصيد: {balance} ريال\n⭐ النقاط: {points}",
            reply_markup=kb.main_user_keyboard()
        )
    else:
        await call.answer("⚠️ لم تشترك بعد في جميع القنوات!", show_alert=True)

# ================== عرض الرصيد ==================
async def show_balance(call: CallbackQuery):
    """عرض رصيد المستخدم ونقاطه"""
    user_id = call.from_user.id
    balance, is_vip, points = await db.get_user(user_id)
    
    text = (
        "💳 معلومات حسابك:\n\n"
        f"💰 الرصيد: {balance} ريال\n"
        f"⭐ النقاط: {points}\n"
        f"👑 VIP: {'نعم ✅' if is_vip else 'لا ❌'}\n\n"
        f"📊 إحصائياتك:\n"
        f"• كل إعلان = 10 نقاط\n"
        f"• 100 نقطة = 1 ريال"
    )
    
    await call.message.answer(text)
    await call.answer()

# ================== قائمة الفعاليات ==================
async def show_giveaways(call: CallbackQuery):
    """عرض الفعاليات النشطة"""
    # جلب الفعاليات النشطة من قاعدة البيانات
    async with __import__('aiosqlite').connect(db.DB_NAME) as db_conn:
        async with db_conn.execute("SELECT id, title, prize FROM giveaways WHERE is_active = 1") as cursor:
            giveaways = await cursor.fetchall()
    
    if not giveaways:
        await call.message.answer("🎁 لا توجد فعاليات نشطة حالياً.")
        await call.answer()
        return
    
    text = "🎁 الفعاليات النشطة:\n\n"
    buttons = []
    
    for g_id, title, prize in giveaways:
        text += f"🏆 {title}\n🎁 الجائزة: {prize}\n\n"
        buttons.append([InlineKeyboardButton(
            text="🎯 مشاركة في السحب",
            callback_data=f"join_giveaway_{g_id}"
        )])
    
    await call.message.answer(text, reply_markup=InlineKeyboardMarkup(inline_keyboard=buttons))
    await call.answer()

# ================== الدفع (Pre-checkout) ==================
async def pre_checkout(pre_checkout_query: PreCheckoutQuery):
    """التحقق من الدفع قبل إتمامه"""
    await pre_checkout_query.answer(ok=True)

# ================== الدفع الناجح ==================
async def successful_payment(message: Message):
    """عند نجاح عملية الدفع"""
    user_id = message.from_user.id
    amount = message.successful_payment.total_amount / 100  # تحويل من kopecks
    
    # إضافة الرصيد
    await db.add_balance(user_id, amount)
    
    # تسجيل المدفوعة
    await db.add_payment(user_id, amount, "payment")
    
    await message.answer(
        f"✅ تم الدفع بنجاح!\n"
        f"💰 تم إضافة {amount} ريال إلى رصيدك."
    )

# ================== زر "رصيد" من القائمة الرئيسية ==================
async def show_balance_command(message: Message):
    """عرض الرصيد عبر أمر مباشر"""
    user_id = message.from_user.id
    balance, is_vip, points = await db.get_user(user_id)
    
    text = (
        "💳 معلومات حسابك:\n\n"
        f"💰 الرصيد: {balance} ريال\n"
        f"⭐ النقاط: {points}\n"
        f"👑 VIP: {'نعم ✅' if is_vip else 'لا ❌'}"
    )
    
    await message.answer(text)

# ================== تسجيل كل الـ handlers للاستخدام في main.py ==================
# هذه الدوال تُسجَّل في main.py عبر dp.message.register() و dp.callback_query.register()
