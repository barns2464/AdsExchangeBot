import asyncio
import time
import random
import string
from datetime import datetime
from aiogram import types, F, Bot
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton, PreCheckoutQuery

import database as db
import keyboards as kb

from config import BOT_TOKEN, ADMIN_ID

# ================== حالات المستخدم ==================
class UserStates(StatesGroup):
    waiting_for_ad_link = State()
    waiting_for_ad_text = State()
    waiting_for_group_link = State()
    waiting_for_payment_proof = State()

# ================== قاموس حماية السبام ==================
spam_tracker = {}

# ================================================================
# 🆕 دالة ذكية: تعديل في المكان، وإذا فشل يرسل جديدة
# ================================================================
async def smart_edit(call, text, reply_markup=None, parse_mode=None):
    try:
        await call.message.edit_text(text, reply_markup=reply_markup, parse_mode=parse_mode)
    except Exception:
        await call.message.answer(text, reply_markup=reply_markup, parse_mode=parse_mode)

# ================== التحقق من الاشتراك الإجباري ==================
async def check_subscription(user_id: int, bot: Bot) -> bool:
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
    now = time.time()
    if user_id not in spam_tracker:
        spam_tracker[user_id] = []
    spam_tracker[user_id] = [t for t in spam_tracker[user_id] if now - t < 10]
    if len(spam_tracker[user_id]) >= 5:
        return False
    spam_tracker[user_id].append(now)
    return True

# ================== /start — مع الوسام + الإحالة ==================
async def cmd_start(message: Message):
    user_id = message.from_user.id
    username = message.from_user.username or ""
    
    # تسجيل المستخدم
    await db.add_user(user_id, username)
    
    # معالجة الإحالة (Deep Link)
    args = message.text.split() if message.text else []
    if len(args) > 1 and args[1].startswith("REF_"):
        ref_code = args[1]
        # البحث عن صاحب الكود
        c = await db.get_conn()
        cur = await c.execute("SELECT user_id FROM users WHERE referral_code = ?", (ref_code,))
        referrer = await cur.fetchone()
        if referrer and referrer[0] != user_id:
            success, msg = await db.process_referral(user_id, referrer[0])
            if success:
                await message.answer(f"🎉 تم تفعيل كود الإحالة! حصلت على 10 نقاط")
    
    # التحقق من الاشتراك
    if not await check_subscription(user_id, message.bot):
        await send_subscription_message(message)
        return
    
    # حماية السبام
    spam_protected = await db.get_setting("spam_protection", 1)
    if spam_protected and not check_spam(user_id):
        await message.answer("⚠️ تم إيقافك مؤقتاً بسبب الإرسال السريع.")
        return
    
    # جلب بيانات المستخدم الكاملة
    user_data = await db.get_user_full(user_id)
    balance = user_data['balance'] if user_data else 0
    is_vip = user_data['is_vip'] if user_data else 0
    points = user_data['points'] if user_data else 0
    badge = user_data['badge'] if user_data else 'bronze'
    level = user_data['level'] if user_data else 1
    
    # معلومات الوسام
    badge_info = await db.get_badge_info(badge)
    
    # مكافأة الدخول اليومي
    today = datetime.now().strftime("%Y-%m-%d")
    last_login = user_data['last_daily_login'] if user_data else None
    
    daily_msg = ""
    if last_login != today:
        # تحديث آخر دخول
        c = await db.get_conn()
        await c.execute("UPDATE users SET last_daily_login = ? WHERE user_id = ?", (today, user_id))
        await c.commit()
        
        # إكمال مهمة الدخول اليومي
        completed, pts = await db.complete_quest(user_id, 'daily_login')
        if completed:
            daily_msg = f"\n🎁 مكافأة الدخول اليومي: +{pts} نقطة\n"
    
    # رسالة الترحيب
    welcome_msg = await db.get_auto_message("welcome") or "أهلاً بك في بوت النسر! 🦅"
    
    text = (
        f"{welcome_msg}\n\n"
        f"👤 المستخدم: {message.from_user.first_name} {badge_info['emoji']} [{badge_info['name']}]\n"
        f"📊 المستوى: {level}\n"
        f"💰 الرصيد: {balance} ريال\n"
        f"⭐ النقاط: {points}\n"
        f"👑 VIP: {'نعم ✅' if is_vip else 'لا ❌'}\n"
        f"{daily_msg}"
        f"📋 اختر من القائمة:"
    )
    
    await message.answer(text, reply_markup=kb.main_user_keyboard())

# ================== القائمة الرئيسية (زر الرجوع) ==================
async def show_main_menu(call: CallbackQuery):
    """✅ handler جديد لزر main_menu"""
    await call.answer()
    user_id = call.from_user.id
    balance, is_vip, points = await db.get_user(user_id)
    text = f"📋 **القائمة الرئيسية**\n\n💰 الرصيد: {balance} ريال\n⭐ النقاط: {points}"
    await smart_edit(call, text, kb.main_user_keyboard(), parse_mode="Markdown")

# ================== معالجة رابط الإعلان ==================
async def process_link(message: Message, state: FSMContext):
    user_id = message.from_user.id
    
    if not await check_subscription(user_id, message.bot):
        await send_subscription_message(message)
        return
    
    spam_protected = await db.get_setting("spam_protection", 1)
    if spam_protected and not check_spam(user_id):
        await message.answer("⚠️ تم إيقافك مؤقتاً.")
        return
    
    text = message.text.strip()
    if not text.startswith("https://t.me/") and not text.startswith("@"):
        await message.answer("❌ الرجاء إرسال رابط صحيح (يبدأ بـ https://t.me/ أو @)")
        return
    
    await state.update_data(group_link=text)
    await message.answer("📝 الآن أرسل نص الإعلان:")
    await state.set_state(UserStates.waiting_for_ad_text)

# ================== معالجة نص الإعلان ==================
async def process_text(message: Message, state: FSMContext):
    user_id = message.from_user.id
    data = await state.get_data()
    group_link = data.get("group_link")
    ad_text = message.text
    
    # إضافة الإعلان
    ad_id = await db.add_ad(user_id, group_link, ad_text)
    
    # رسالة تأكيد
    confirm_msg = await db.get_auto_message("ad_submitted") or "تم استلام إعلانك ✅"
    await message.answer(f"{confirm_msg}\n\n🆔 رقم الإعلان: {ad_id}")
    
    # إكمال مهمة إرسال إعلان
    await db.complete_quest(user_id, 'send_ad')
    
    await state.clear()

# ================== إضافة إعلان (Callback) ==================
async def cb_add_ad(call: CallbackQuery, state: FSMContext):
    user_id = call.from_user.id
    
    if not await check_subscription(user_id, call.bot):
        await send_subscription_message(call.message)
        await call.answer()
        return
    
    await call.message.answer(
        "📢 لإضافة إعلان:\n\n"
        "1️⃣ أرسل رابط المجموعة/القناة\n"
        "2️⃣ ثم أرسل نص الإعلان\n\n"
        "⚠️ كل إعلان = 10 نقاط مكافأة ⭐"
    )
    await state.set_state(UserStates.waiting_for_ad_link)
    await call.answer()

# ================== إضافة مجموعة/قناة ==================
async def cb_add_group(call: CallbackQuery, state: FSMContext):
    user_id = call.from_user.id
    
    if not await check_subscription(user_id, call.bot):
        await send_subscription_message(call.message)
        await call.answer()
        return
    
    await call.message.answer(
        "🏢 لإضافة مجموعة أو قناة:\n\n"
        "1️⃣ تأكد أن البوت **أدمن** فيها\n"
        "2️⃣ أرسل الرابط (مثل: https://t.me/example)\n\n"
        "⚠️ سيتم مراجعة الطلب",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="❌ إلغاء", callback_data="cancel_group")]
        ])
    )
    await state.set_state(UserStates.waiting_for_group_link)
    await call.answer()

async def process_group_link(message: Message, state: FSMContext):
    user_id = message.from_user.id
    text = message.text.strip()
    
    username = None
    if text.startswith("https://t.me/"):
        username = text.replace("https://t.me/", "").replace("/", "")
    elif text.startswith("@"):
        username = text.replace("@", "")
    
    if not username:
        await message.answer("❌ رابط غير صحيح")
        return
    
    try:
        chat = await message.bot.get_chat(f"@{username}")
        chat_type = chat.type
        chat_id = chat.id
        title = chat.title or username
        
        member = await message.bot.get_chat_member(chat_id, message.bot.id)
        if member.status not in ("administrator", "creator"):
            await message.answer("❌ البوت يجب أن يكون أدمن في المجموعة/القناة أولاً!")
            await state.clear()
            return
        
        await db.add_group_with_type(chat_id, title, user_id, chat_type, username)
        
        icon = "📢" if chat_type == "channel" else "👥"
        type_name = "قناة" if chat_type == "channel" else "مجموعة"
        
        await message.answer(
            f"✅ تم إرسال طلب إضافة {type_name}:\n\n"
            f"{icon} الاسم: {title}\n"
            f"🔗 @{username}\n"
            f"📊 النوع: {type_name}\n\n"
            f"⏳ سيتم مراجعة الطلب"
        )
    except Exception as e:
        await message.answer(f"❌ حدث خطأ: {str(e)}")
    
    await state.clear()

async def cancel_group(call: CallbackQuery, state: FSMContext):
    await state.clear()
    await call.answer("ℹ️ تم إلغاء العملية.", show_alert=True)

# ================== المشاركة في السحب ==================
async def cb_join_giveaway(call: CallbackQuery):
    user_id = call.from_user.id
    parts = call.data.split("_")
    if len(parts) < 3:
        await call.answer("❌ بيانات غير صحيحة", show_alert=True)
        return
    
    try:
        giveaway_id = int(parts[2])
    except ValueError:
        await call.answer("❌ معرف غير صحيح", show_alert=True)
        return
    
    if not await check_subscription(user_id, call.bot):
        await send_subscription_message(call.message)
        await call.answer()
        return
    
    # خصم نقاط للمشاركة
    success = await db.spend_points(user_id, 50, "مشاركة في سحب")
    if not success:
        await call.message.answer("⚠️ رصيدك لا يكفي! تحتاج 50 نقطة للمشاركة.")
        await call.answer()
        return
    
    try:
        await db.join_giveaway(giveaway_id, user_id)
        await call.message.answer("✅ تم تسجيلك في السحب! حظاً موفقاً 🎉")
    except Exception:
        await call.message.answer("⚠️ أنت مسجل بالفعل.")
    
    await call.answer()

# ================== التحقق من الاشتراك ==================
async def check_subscription_callback(call: CallbackQuery):
    user_id = call.from_user.id
    
    if await check_subscription(user_id, call.bot):
        await call.message.delete()
        await call.message.answer("✅ تم التحقق!")
        await db.complete_quest(user_id, 'subscribe_channel')
        balance, is_vip, points = await db.get_user(user_id)
        await call.message.answer(
            f"💰 الرصيد: {balance} ريال\n⭐ النقاط: {points}",
            reply_markup=kb.main_user_keyboard()
        )
    else:
        await call.answer("⚠️ لم تشترك بعد!", show_alert=True)

# ================== عرض الرصيد ==================
async def show_balance(call: CallbackQuery):
    user_id = call.from_user.id
    user_data = await db.get_user_full(user_id)
    balance = user_data['balance'] if user_data else 0
    is_vip = user_data['is_vip'] if user_data else 0
    points = user_data['points'] if user_data else 0
    badge = user_data['badge'] if user_data else 'bronze'
    level = user_data['level'] if user_data else 1
    
    badge_info = await db.get_badge_info(badge)
    
    text = (
        "💳 معلومات حسابك:\n\n"
        f"👤 {call.from_user.first_name} {badge_info['emoji']} [{badge_info['name']}]\n"
        f"📊 المستوى: {level}\n"
        f"💰 الرصيد: {balance} ريال\n"
        f"⭐ النقاط: {points}\n"
        f"👑 VIP: {'نعم ✅' if is_vip else 'لا ❌'}\n\n"
        f"📊 إحصائياتك:\n"
        f"• كل إعلان = 10 نقاط\n"
        f"• 100 نقطة = بث في 10 قنوات\n"
        f"• 50 نقطة = مشاركة في سحب"
    )
    
    await call.answer()
    await smart_edit(call, text, kb.main_user_keyboard(), parse_mode="Markdown")

# ================== قائمة الفعاليات ==================
async def show_giveaways(call: CallbackQuery):
    giveaways = await db.get_active_giveaways()
    
    if not giveaways:
        await call.answer()
        await smart_edit(call, "🎁 لا توجد فعاليات نشطة حالياً.", kb.main_user_keyboard())
        return
    
    text = "🎁 الفعاليات النشطة:\n\n"
    buttons = []
    
    for g_id, title, prize in giveaways:
        text += f"🏆 {title}\n🎁 الجائزة: {prize}\n\n"
        buttons.append([InlineKeyboardButton(
            text="🎯 مشاركة (50 نقطة)",
            callback_data=f"join_giveaway_{g_id}"
        )])
    
    buttons.append([InlineKeyboardButton(text="⬅️ رجوع", callback_data="main_menu")])
    
    await call.answer()
    await smart_edit(call, text, InlineKeyboardMarkup(inline_keyboard=buttons), parse_mode="Markdown")

# ================== دعوة الأصدقاء (جديد!) ==================
async def invite_friends(call: CallbackQuery):
    user_id = call.from_user.id
    
    # الحصول على كود الإحالة
    ref_code = await db.get_referral_code(user_id)
    ref_link = f"https://t.me/{call.bot.username}?start={ref_code}"
    
    # إحصائيات الإحالة
    stats = await db.get_referral_stats(user_id)
    total = stats[0] if stats else 0
    
    text = (
        "👥 **نظام دعوة الأصدقاء**\n\n"
        f"🔗 **رابط الإحالة الخاص بك:**\n{ref_link}\n\n"
        f"📊 **إحصائياتك:**\n"
        f"• عدد المدعوين: {total}\n"
        f"• نقاط لكل دعوة: 20 نقطة\n"
        f"• نقاط للمدعو: 10 نقاط\n\n"
        f"📤 **شارك الرابط مع أصدقائك!**\n"
        f"كلما انضم صديق عبر رابطك، تحصل على 20 نقطة فوراً!"
    )
    
    markup = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📤 مشاركة الرابط", switch_inline_query=ref_link)],
        [InlineKeyboardButton(text="⬅️ رجوع", callback_data="main_menu")]
    ])
    
    await call.answer()
    await smart_edit(call, text, markup, parse_mode="Markdown")

# ================== المهام اليومية (جديد!) ==================
async def daily_quests(call: CallbackQuery):
    user_id = call.from_user.id
    quests = await db.get_daily_quests(user_id)
    
    quest_names = {
        'daily_login': '🌅 الدخول اليومي',
        'send_ad': '📢 إرسال إعلان',
        'invite_friend': '👥 دعوة صديق',
        'subscribe_channel': '📢 الاشتراك في قناة'
    }
    
    quest_rewards = {
        'daily_login': 2, 'send_ad': 10, 'invite_friend': 20, 'subscribe_channel': 5
    }
    
    text = "📋 **مهام اليوم**\n\n"
    buttons = []
    
    for quest_key, quest_name in quest_names.items():
        completed = quests.get(quest_key, 0)
        reward = quest_rewards.get(quest_key, 1)
        status = "✅" if completed else "⬜"
        text += f"{status} {quest_name} — {reward} نقطة\n"
        
        if not completed:
            buttons.append([InlineKeyboardButton(
                text=f"✅ إكمال {quest_name}",
                callback_data=f"complete_quest_{quest_key}"
            )])
    
    buttons.append([InlineKeyboardButton(text="⬅️ رجوع", callback_data="main_menu")])
    
    await call.answer()
    await smart_edit(call, text, InlineKeyboardMarkup(inline_keyboard=buttons), parse_mode="Markdown")

# ================================================================
# ✅ الإصلاح الجذري: parse صحيح لـ quest_type
# ================================================================
async def complete_quest_handler(call: CallbackQuery):
    user_id = call.from_user.id
    # ✅ maxsplit=2 حتى لا ينكسر send_ad / invite_friend / subscribe_channel
    quest_type = call.data.split("_", 2)[2]
    
    completed, points = await db.complete_quest(user_id, quest_type)
    
    if completed:
        await call.answer(f"✅ +{points} نقطة", show_alert=True)
    else:
        await call.answer("⚠️ هذه المهمة مكتملة اليوم بالفعل", show_alert=True)
    
    # ✅ إعادة عرض القائمة المحدّثة (تختفي الأزرار المكتملة)
    await daily_quests(call)

# ================== أوسمتي (جديد!) ==================
async def my_badge(call: CallbackQuery):
    user_id = call.from_user.id
    user_data = await db.get_user_full(user_id)
    
    badge = user_data['badge'] if user_data else 'bronze'
    total_earned = user_data['total_earned'] if user_data else 0
    badge_info = await db.get_badge_info(badge)
    
    # الوسام التالي
    next_badge = None
    if badge == 'bronze':
        next_badge = {'emoji': '🥈', 'name': 'فضي', 'min': 500}
    elif badge == 'silver':
        next_badge = {'emoji': '🥇', 'name': 'ذهبي', 'min': 2000}
    elif badge == 'gold':
        next_badge = {'emoji': '💎', 'name': 'ماسي', 'min': 5000}
    
    text = (
        f"🏅 **وسامك الحالي:** {badge_info['emoji']} {badge_info['name']}\n\n"
        f"📊 النقاط المكتسبة: {total_earned}\n"
    )
    
    if next_badge:
        remaining = max(0, next_badge['min'] - total_earned)
        text += f"\n🎯 الوسام التالي: {next_badge['emoji']} {next_badge['name']}\n"
        text += f"📈 المتبقي: {remaining} نقطة"
    
    markup = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="⬅️ رجوع", callback_data="main_menu")]
    ])
    
    await call.answer()
    await smart_edit(call, text, markup, parse_mode="Markdown")

# ================== الدفع (Pre-checkout) ==================
async def pre_checkout(pre_checkout_query: PreCheckoutQuery):
    await pre_checkout_query.answer(ok=True)

# ================== الدفع الناجح ==================
async def successful_payment(message: Message):
    user_id = message.from_user.id
    amount = message.successful_payment.total_amount / 100
    
    await db.add_balance(user_id, amount)
    await db.add_payment(user_id, amount, "payment")
    
    await message.answer(f"✅ تم الدفع بنجاح!\n💰 تم إضافة {amount} ريال إلى رصيدك.")

# ================== زر "رصيد" من القائمة الرئيسية ==================
async def show_balance_command(message: Message):
    user_id = message.from_user.id
    balance, is_vip, points = await db.get_user(user_id)
    
    text = (
        "💳 معلومات حسابك:\n\n"
        f"💰 الرصيد: {balance} ريال\n"
        f"⭐ النقاط: {points}\n"
        f"👑 VIP: {'نعم ✅' if is_vip else 'لا ❌'}"
    )
    
    await message.answer(text)
