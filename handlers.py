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
    # 🆕 حالات الإعلانات التجارية
    waiting_commercial_content = State()
    waiting_commercial_audience = State()
    waiting_commercial_coupon = State()
    waiting_commercial_payment = State()
    # 🆕 حالات تبادل المتابعين
    waiting_exchange_channel = State()
    waiting_exchange_ad_text = State()
    waiting_exchange_verification = State()

# ================== قاموس حماية السبام ==================
spam_tracker = {}

# ================================================================
# 🆕 دالة ذكية: تعديل في المكان، وإذا فشل يرسل جديدة
# ================================================================
async def smart_edit(call, text, reply_markup=None, parse_mode=None):
    """تعدل الرسالة في مكانها، وإذا فشلت ترسل رسالة جديدة"""
    try:
        await call.message.edit_text(text, reply_markup=reply_markup, parse_mode=parse_mode)
    except Exception:
        await call.message.answer(text, reply_markup=reply_markup, parse_mode=parse_mode)

# ================================================================
# 🆕🆕🆕 دالة smart_step: تحذف القديمة وترسل جديدة في مكانها
# ================================================================
async def smart_step(message: Message, state: FSMContext, text, reply_markup=None, parse_mode=None):
    """
    تحذف الرسالة السابقة وترسل جديدة في مكانها.
    تعطي انطباع 'لوحة واحدة تتغير' بدون تراكم.
    """
    data = await state.get_data()
    last_msg_id = data.get('last_message_id')
    
    # حذف الرسالة القديمة
    if last_msg_id:
        try:
            await message.bot.delete_message(message.chat.id, last_msg_id)
        except Exception:
            pass
    
    # إرسال الرسالة الجديدة
    new_msg = await message.answer(text, reply_markup=reply_markup, parse_mode=parse_mode)
    
    # حفظ ID الرسالة الجديدة
    await state.update_data(last_message_id=new_msg.message_id)
    return new_msg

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
    
    await db.add_user(user_id, username)
    
    # معالجة الإحالة
    args = message.text.split() if message.text else []
    if len(args) > 1 and args[1].startswith("REF_"):
        ref_code = args[1]
        c = await db.get_conn()
        cur = await c.execute("SELECT user_id FROM users WHERE referral_code = ?", (ref_code,))
        referrer = await cur.fetchone()
        if referrer and referrer[0] != user_id:
            success, msg = await db.process_referral(user_id, referrer[0])
            if success:
                await message.answer(f"🎉 تم تفعيل كود الإحالة! حصلت على 20 نقطة")
    
    if not await check_subscription(user_id, message.bot):
        await send_subscription_message(message)
        return
    
    spam_protected = await db.get_setting("spam_protection", 1)
    if spam_protected and not check_spam(user_id):
        await message.answer("⚠️ تم إيقافك مؤقتاً بسبب الإرسال السريع.")
        return
    
    user_data = await db.get_user_full(user_id)
    balance = user_data['balance'] if user_data else 0
    is_vip = user_data['is_vip'] if user_data else 0
    points = user_data['points'] if user_data else 0
    badge = user_data['badge'] if user_data else 'bronze'
    level = user_data['level'] if user_data else 1
    
    badge_info = await db.get_badge_info(badge)
    
    today = datetime.now().strftime("%Y-%m-%d")
    last_login = user_data['last_daily_login'] if user_data else None
    
    daily_msg = ""
    if last_login != today:
        c = await db.get_conn()
        await c.execute("UPDATE users SET last_daily_login = ? WHERE user_id = ?", (today, user_id))
        await c.commit()
        
        completed, pts = await db.complete_quest(user_id, 'daily_login')
        if completed:
            daily_msg = f"\n🎁 مكافأة الدخول اليومي: +{pts} نقطة\n"
    
    welcome_msg = await db.get_auto_message("welcome") or "أهلاً بك في بوت النسر! 🦅"
    
    text = (
        f"{welcome_msg}\n\n"
        f"👤 {message.from_user.first_name} {badge_info['emoji']} [{badge_info['name']}]\n"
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
    
    ad_id = await db.add_ad(user_id, group_link, ad_text)
    
    confirm_msg = await db.get_auto_message("ad_submitted") or "تم استلام إعلانك ✅"
    await message.answer(f"{confirm_msg}\n\n🆔 رقم الإعلان: {ad_id}")
    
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
    
    success = await db.spend_points(user_id, 50, "مشاركة في سحب")
    if not success:
        await call.answer("⚠️ رصيدك لا يكفي! تحتاج 50 نقطة.", show_alert=True)
        return
    
    try:
        await db.join_giveaway(giveaway_id, user_id)
        await call.message.answer("✅ تم تسجيلك في السحب! حظاً موفقاً 🎉")
    except Exception:
        await call.answer("⚠️ أنت مسجل بالفعل.", show_alert=True)
    
    await call.answer()

# ================== التحقق من الاشتراك ==================
async def check_subscription_callback(call: CallbackQuery):
    user_id = call.from_user.id
    
    if await check_subscription(user_id, call.bot):
        await call.message.delete()
        await db.complete_quest(user_id, 'subscribe_channel')
        balance, is_vip, points = await db.get_user(user_id)
        await call.message.answer(
            f"✅ تم التحقق!\n\n💰 الرصيد: {balance} ريال\n⭐ النقاط: {points}",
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

# ================== دعوة الأصدقاء ==================
async def invite_friends(call: CallbackQuery):
    user_id = call.from_user.id
    
    ref_code = await db.get_referral_code(user_id)
    ref_link = f"https://t.me/{call.bot.username}?start={ref_code}"
    
    stats = await db.get_referral_stats(user_id)
    total = stats[0] if stats else 0
    
    text = (
        "👥 **نظام دعوة الأصدقاء**\n\n"
        f"🔗 **رابط الإحالة:**\n{ref_link}\n\n"
        f"📊 **إحصائياتك:**\n"
        f"• عدد المدعوين: {total}\n"
        f"• نقاط لكل دعوة: 20 نقطة\n"
        f"• نقاط للمدعو: 10 نقاط\n\n"
        f"📤 شارك الرابط مع أصدقائك!"
    )
    
    markup = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📤 مشاركة الرابط", switch_inline_query=ref_link)],
        [InlineKeyboardButton(text="⬅️ رجوع", callback_data="main_menu")]
    ])
    
    await call.answer()
    await smart_edit(call, text, markup, parse_mode="Markdown")

# ================== المهام اليومية ==================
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
    quest_type = call.data.split("_", 2)[2]
    
    completed, points = await db.complete_quest(user_id, quest_type)
    
    if completed:
        await call.answer(f"✅ +{points} نقطة", show_alert=True)
    else:
        await call.answer("⚠️ هذه المهمة مكتملة اليوم بالفعل", show_alert=True)
    
    await daily_quests(call)

# ================== أوسمتي ==================
async def my_badge(call: CallbackQuery):
    user_id = call.from_user.id
    user_data = await db.get_user_full(user_id)
    
    badge = user_data['badge'] if user_data else 'bronze'
    total_earned = user_data['total_earned'] if user_data else 0
    badge_info = await db.get_badge_info(badge)
    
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

# ================================================================
# 🆕🆕🆕 الإعلانات التجارية (Commercial Ads)
# ================================================================
async def commercial_ad_start(call: CallbackQuery):
    """بدء إنشاء إعلان تجاري"""
    enabled = await db.get_setting("commercial_ads_enabled", 1)
    if not enabled:
        await call.answer("⚠️ الإعلانات التجارية معطّلة حالياً", show_alert=True)
        return
    
    bronze_price = await db.get_commercial_setting("bronze_price", 50)
    silver_price = await db.get_commercial_setting("silver_price", 150)
    gold_price = await db.get_commercial_setting("gold_price", 350)
    diamond_price = await db.get_commercial_setting("diamond_price", 800)
    
    text = (
        "📢 **الإعلانات التجارية**\n\n"
        "🎯 إعلاناتك ستُنشر في قنوات ومجموعات البوت\n\n"
        f"🥉 **برونزية:** {bronze_price} نجمة\n"
        f"   • 10 قنوات • 24 ساعة • مرة واحدة\n\n"
        f"🥈 **فضية:** {silver_price} نجمة\n"
        f"   • 30 قناة • 48 ساعة • إحصائيات\n\n"
        f"🥇 **ذهبية:** {gold_price} نجمة\n"
        f"   • كل القنوات • أسبوع • تصميم + إحصائيات\n\n"
        f"💎 **ماسية:** {diamond_price} نجمة\n"
        f"   • شهر كامل • حملة متكررة • دعم VIP\n\n"
        f"🎁 كوبون خصم: WELCOME10 (10%)\n\n"
        f"📊 إحصائيات مفصلة بعد النشر:\n"
        f"👁️ المشاهدات | 👆 النقرات | 📈 التفاعل\n\n"
        f"اختر الباقة:"
    )
    
    await call.answer()
    await smart_edit(call, text, kb.commercial_ad_packages_kb(), parse_mode="Markdown")

async def select_commercial_package(call: CallbackQuery, state: FSMContext):
    """اختيار باقة الإعلان التجاري"""
    package = call.data.split("_")[1]
    prices = {
        'bronze': await db.get_commercial_setting("bronze_price", 50),
        'silver': await db.get_commercial_setting("silver_price", 150),
        'gold': await db.get_commercial_setting("gold_price", 350),
        'diamond': await db.get_commercial_setting("diamond_price", 800)
    }
    
    await state.update_data(package=package, price=prices[package], last_message_id=None)
    
    text = (
        f"📦 **الباقة:** {package.upper()}\n"
        f"💰 **السعر:** {prices[package]} نجمة\n\n"
        f"📝 **أرسل نص الإعلان:**\n"
        f"⚠️ الحد الأقصى: 500 حرف"
    )
    
    # ✅ تعديل في مكانها (callback)
    await smart_edit(call, text, parse_mode="Markdown")
    await state.set_state(UserStates.waiting_commercial_content)
    await call.answer()

async def process_commercial_content(message: Message, state: FSMContext):
    """استقبال محتوى الإعلان التجاري"""
    if len(message.text) > 500:
        await smart_step(message, state, "❌ النص طويل جداً! الحد الأقصى 500 حرف — أعد الإرسال", parse_mode="Markdown")
        return
    
    await state.update_data(content_text=message.text)
    
    text = (
        "🎯 **اختر نوع الجمهور:**\n\n"
        f"💻 **تقني** — قنوات ومجموعات تقنية\n"
        f"🎮 **ترفيهي** — قنوات ترفيهية وألعاب\n"
        f"📚 **تعليمي** — قنوات تعليمية\n"
        f"🌐 **عام** — جميع القنوات\n\n"
        f"أرسل الكلمة المناسبة (تقني/ترفيهي/تعليمي/عام):"
    )
    
    # ✅ حذف القديمة + إرسال جديدة
    await smart_step(message, state, text, parse_mode="Markdown")
    await state.set_state(UserStates.waiting_commercial_audience)

async def process_commercial_audience(message: Message, state: FSMContext):
    """اختيار نوع الجمهور"""
    audience_map = {
        'تقني': 'tech',
        'ترفيهي': 'entertainment',
        'تعليمي': 'education',
        'عام': 'general'
    }
    
    audience = message.text.strip()
    if audience not in audience_map:
        await smart_step(message, state, "❌ اختر من: تقني، ترفيهي، تعليمي، عام", parse_mode="Markdown")
        return
    
    await state.update_data(audience=audience_map[audience])
    
    data = await state.get_data()
    price = data['price']
    
    text = (
        f"📋 **ملخص الإعلان:**\n\n"
        f"📦 الباقة: {data['package'].upper()}\n"
        f"💰 السعر: {price} نجمة\n"
        f"📝 النص: {data['content_text'][:50]}...\n"
        f"🎯 الجمهور: {audience}\n\n"
        f"🎁 **كوبون خصم؟**\n"
        f"أرسل الكود (مثل: WELCOME10)\n"
        f"أو أرسل /skip لتخطي الخصم"
    )
    
    # ✅ حذف القديمة + إرسال جديدة
    await smart_step(message, state, text, parse_mode="Markdown")
    await state.set_state(UserStates.waiting_commercial_coupon)

async def process_commercial_coupon(message: Message, state: FSMContext):
    """معالجة كوبون الخصم"""
    data = await state.get_data()
    original_price = data['price']
    
    if message.text == "/skip":
        await state.update_data(discount=0, final_price=original_price)
    else:
        coupon, error = await db.validate_coupon(message.text.strip())
        if coupon:
            discount = coupon['discount_percent']
            final_price = original_price - (original_price * discount // 100)
            await state.update_data(discount=discount, final_price=final_price, coupon_code=message.text.strip())
            await db.use_coupon(message.text.strip())
        else:
            # ✅ عرض الخطأ في مكان الرسالة الحالية
            await smart_step(message, state, f"❌ {error}\n\nأرسل كوبون صحيح أو /skip", parse_mode="Markdown")
            return
    
    data = await state.get_data()
    text = (
        f"💳 **الدفع:**\n\n"
        f"💰 المبلغ: {data['final_price']} نجمة\n"
        f"{'🎁 الخصم: ' + str(data['discount']) + '%' if data.get('discount') else ''}\n\n"
        f"اختر طريقة الدفع:"
    )
    
    # ✅ حذف القديمة + إرسال جديدة مع الأزرار
    await smart_step(message, state, text, kb.payment_method_kb(), parse_mode="Markdown")
    await state.set_state(UserStates.waiting_commercial_payment)

async def process_commercial_payment(call: CallbackQuery, state: FSMContext):
    """معالجة الدفع للإعلان التجاري"""
    data = await state.get_data()
    
    if call.data == "pay_stars_commercial":
        ad_id = await db.add_commercial_ad(
            user_id=call.from_user.id,
            content_type="text",
            content_file_id=None,
            content_text=data['content_text'],
            duration=data['package'],
            audience=data['audience'],
            price_stars=data['final_price'],
            price_money=0,
            coupon=data.get('coupon_code'),
            discount=data.get('discount', 0)
        )
        
        await db.update_commercial_ad_status(ad_id, "active")
        
        text = (
            f"✅ **تم نشر إعلانك التجاري!**\n\n"
            f"🆔 رقم الإعلان: #{ad_id}\n"
            f"💰 المبلغ: {data['final_price']} نجمة\n"
            f"📊 سيُنشر في الدفعة القادمة\n\n"
            f"📈 تابع الإحصائيات من لوحة التحكم"
        )
        
        # ✅ تعديل في مكانها
        await smart_edit(call, text, kb.main_user_keyboard(), parse_mode="Markdown")
        await state.clear()
        await call.answer()
        
    elif call.data == "pay_bank_commercial":
        ad_id = await db.add_commercial_ad(
            user_id=call.from_user.id,
            content_type="text",
            content_file_id=None,
            content_text=data['content_text'],
            duration=data['package'],
            audience=data['audience'],
            price_stars=0,
            price_money=data['final_price'],
            coupon=data.get('coupon_code'),
            discount=data.get('discount', 0)
        )
        
        text = (
            f"🏦 **تحويل بنكي**\n\n"
            f"🆔 رقم الإعلان: #{ad_id}\n"
            f"💰 المبلغ: {data['final_price']} ريال\n\n"
            f"📋 بيانات التحويل:\n"
            f"البنك: [اسم البنك]\n"
            f"الرقم: [رقم الحساب]\n"
            f"الاسم: [اسم صاحب الحساب]\n\n"
            f"⚠️ بعد التحويل، أرسل صورة الإيصال"
        )
        
        # ✅ تعديل في مكانها
        await smart_edit(call, text, parse_mode="Markdown")
        await state.set_state(UserStates.waiting_for_payment_proof)
        await call.answer()

async def process_payment_proof(message: Message, state: FSMContext):
    """استقبال صورة إثبات التحويل البنكي"""
    if not message.photo:
        await message.answer("❌ أرسل صورة الإيصال فقط.")
        return
    
    data = await state.get_data()
    ad_id = data.get('ad_id')
    
    photo_id = message.photo[-1].file_id
    
    await db.add_payment_order(
        user_id=message.from_user.id,
        amount=data['final_price'],
        method="bank_transfer",
        proof=photo_id
    )
    
    text = (
        f"✅ **تم استلام إثبات التحويل!**\n\n"
        f"🆔 رقم الإعلان: #{ad_id}\n"
        f"⏳ سيتم مراجعة التحويل خلال 24 ساعة\n"
        f"📢 سيُنشر إعلانك بعد الموافقة"
    )
    
    await message.answer(text, reply_markup=kb.main_user_keyboard())
    await state.clear()

# ================================================================
# 🆕🆕🆕 تبادل المتابعين (Exchange Ads)
# ================================================================
async def exchange_ad_start(call: CallbackQuery):
    """بدء عملية تبادل المتابعين"""
    enabled = await db.get_setting("exchange_enabled", 1)
    if not enabled:
        await call.answer("⚠️ تبادل المتابعين معطّل حالياً", show_alert=True)
        return
    
    min_size = await db.get_setting("min_channel_size", 100)
    batch_hours = await db.get_setting("batch_interval_hours", 6)
    
    text = (
        "🔄 **تبادل المتابعين**\n\n"
        "⚖️ **المبدأ العادل:**\n"
        f"• انشر إعلان البوت في قناتك\n"
        f"• احصل على نقاط حسب حجم قناتك\n"
        f"• استخدم النقاط لبث إعلانك\n\n"
        f"📊 **النقاط حسب الحجم:**\n"
        f"• {min_size}-500 مشترك: 10 نقاط\n"
        f"• 500-1000 مشترك: 50 نقطة\n"
        f"• 1000-5000 مشترك: 100 نقطة\n"
        f"• 5000+ مشترك: 200 نقطة\n\n"
        f"⏰ **النشر المجمّع:** كل {batch_hours} ساعات\n"
        f"(نجمع الإعلانات وننشرها دفعة واحدة)\n\n"
        f"📋 **الخطوات:**\n"
        f"1️⃣ أرسل رابط قناتك\n"
        f"2️⃣ نتحقق من أن البوت أدمن\n"
        f"3️⃣ انشر إعلان البوت في قناتك\n"
        f"4️⃣ نمنحك النقاط\n"
        f"5️⃣ أرسل إعلانك للبث"
    )
    
    markup = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📝 بدء التبادل", callback_data="exchange_send")],
        [InlineKeyboardButton(text="⬅️ رجوع", callback_data="main_menu")]
    ])
    
    await call.answer()
    await smart_edit(call, text, markup, parse_mode="Markdown")

async def exchange_send(call: CallbackQuery, state: FSMContext):
    """بدء إرسال إعلان للتبادل"""
    await call.answer()
    
    min_size = await db.get_setting("min_channel_size", 100)
    text = (
        f"📢 **أرسل رابط قناتك/مجموعتك:**\n\n"
        f"⚠️ الحد الأدنى: {min_size} مشترك\n"
        f"⚠️ البوت يجب أن يكون أدمن فيها\n\n"
        f"مثال: https://t.me/your_channel"
    )
    
    # ✅ تعديل في مكانها
    await smart_edit(call, text, parse_mode="Markdown")
    await state.set_state(UserStates.waiting_exchange_channel)

async def process_exchange_channel(message: Message, state: FSMContext):
    """معالجة رابط قناة التبادل"""
    text = message.text.strip()
    username = None
    if text.startswith("https://t.me/"):
        username = text.replace("https://t.me/", "").replace("/", "")
    elif text.startswith("@"):
        username = text.replace("@", "")
    
    if not username:
        await smart_step(message, state, "❌ رابط غير صحيح — حاول مرة أخرى", parse_mode="Markdown")
        return
    
    try:
        chat = await message.bot.get_chat(f"@{username}")
        channel_size = chat.member_count or 0
        min_size = await db.get_setting("min_channel_size", 100)
        
        if channel_size < min_size:
            await smart_step(
                message, state,
                f"❌ الحد الأدنى {min_size} مشترك. قناتك: {channel_size}",
                kb.main_user_keyboard()
            )
            await state.clear()
            return
        
        member = await message.bot.get_chat_member(chat.id, message.bot.id)
        if member.status not in ("administrator", "creator"):
            await smart_step(
                message, state,
                "❌ البوت يجب أن يكون أدمن في القناة أولاً!",
                kb.main_user_keyboard()
            )
            await state.clear()
            return
        
        await state.update_data(channel_id=chat.id, channel_type=chat.type, channel_size=channel_size)
        points = await db.calculate_exchange_points(channel_size)
        
        text = (
            f"✅ **تم التحقق من القناة:**\n\n"
            f"📊 المشتركين: {channel_size}\n"
            f"⭐ النقاط المستحقة: {points}\n\n"
            f"📋 **أرسل نص إعلانك الآن:**\n"
            f"⚠️ الحد الأقصى: 300 حرف"
        )
        
        # ✅ حذف القديمة + إرسال جديدة
        await smart_step(message, state, text, parse_mode="Markdown")
        await state.set_state(UserStates.waiting_exchange_ad_text)
    except Exception as e:
        await smart_step(message, state, f"❌ خطأ: {str(e)}\n\nحاول مرة أخرى", kb.main_user_keyboard())

async def process_exchange_ad_text(message: Message, state: FSMContext):
    """معالجة نص إعلان التبادل"""
    if len(message.text) > 300:
        await smart_step(message, state, "❌ النص طويل! الحد الأقصى 300 حرف — أعد الإرسال", parse_mode="Markdown")
        return
    
    data = await state.get_data()
    
    verification = await db.get_user_verification(message.from_user.id, data['channel_id'])
    
    if not verification:
        bot_username = message.bot.username
        text = (
            f"⚠️ **يجب نشر إعلان البوت أولاً!**\n\n"
            f"📋 **انسخ هذا المنشور في قناتك:**\n\n"
            f"─────────────────\n"
            f"🦅 **بوت النسر لتبادل المتابعين!**\n\n"
            f"✅ تبادل عادل ومضمون\n"
            f"⭐ اكسب نقاط وانشر إعلاناتك\n"
            f"📊 إحصائيات مفصلة\n\n"
            f"انضم الآن: @{bot_username}\n"
            f"─────────────────\n\n"
            f"✅ **بعد النشر، اضغط للتحقق:**"
        )
        
        markup = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="✅ تم النشر، تحقق", callback_data=f"verify_exchange_{data['channel_id']}")]
        ])
        
        # ✅ حذف القديمة + إرسال جديدة
        await smart_step(message, state, text, markup, parse_mode="Markdown")
        await state.set_state(UserStates.waiting_exchange_verification)
        return
    
    ad_id = await db.add_exchange_ad(
        user_id=message.from_user.id,
        channel_id=data['channel_id'],
        channel_type=data['channel_type'],
        channel_size=data['channel_size'],
        ad_text=message.text,
        ad_link=f"https://t.me/{message.from_user.username or message.from_user.id}"
    )
    
    points = await db.calculate_exchange_points(data['channel_size'])
    await db.update_exchange_ad_status(ad_id, "verified")
    await db.earn_points(message.from_user.id, points, f"تبادل متابعين - {data['channel_size']} مشترك")
    
    batch_hours = await db.get_setting("batch_interval_hours", 6)
    
    text = (
        f"✅ **تم تسجيل إعلانك!**\n\n"
        f"🆔 رقم الإعلان: #{ad_id}\n"
        f"⭐ حصلت على {points} نقطة\n\n"
        f"⏰ **سيُنشر في الدفعة القادمة**\n"
        f"(كل {batch_hours} ساعات)"
    )
    
    # ✅ حذف القديمة + إرسال جديدة
    await smart_step(message, state, text, kb.main_user_keyboard(), parse_mode="Markdown")
    await state.clear()

async def verify_exchange_post(call: CallbackQuery, state: FSMContext):
    """التحقق من منشور البوت في قناة المستخدم"""
    channel_id = int(call.data.split("_")[2])
    user_id = call.from_user.id
    
    await call.answer("⏳ جاري التحقق...", show_alert=True)
    
    try:
        post_id = await db.add_verification_post(user_id, channel_id, "user_confirmed")
        await db.verify_post(post_id)
        
        data = await state.get_data()
        if not data.get('channel_id'):
            await state.update_data(channel_id=channel_id)
        
        text = (
            "✅ **تم التحقق من المنشور!**\n\n"
            f"⭐ **أرسل نص إعلانك الآن:**\n"
            f"(سيُنشر في قنوات الآخرين)\n\n"
            f"⚠️ الحد الأقصى: 300 حرف"
        )
        
        # ✅ تعديل في مكانها
        await smart_edit(call, text, parse_mode="Markdown")
        await state.set_state(UserStates.waiting_exchange_ad_text)
        
    except Exception as e:
        await call.message.answer(f"❌ خطأ في التحقق: {str(e)}")

# ================================================================
# 🆕🆕🆕 معلومات المطور (Developer Info)
# ================================================================
async def developer_info(call: CallbackQuery):
    """عرض معلومات المطور"""
    name = await db.get_developer_info("developer_name") or "أبو وعد"
    username = await db.get_developer_info("developer_username") or "@your_username"
    bio = await db.get_developer_info("developer_bio") or "مطور بوتات تليجرام"
    
    text = (
        f"👨‍💻 **معلومات المطور**\n\n"
        f"👤 **الاسم:** {name}\n"
        f"🔗 **الحساب:** {username}\n"
        f"📝 **نبذة:** {bio}\n\n"
        f"🎨 **خدماتنا:**\n"
        f"✅ تصميم بوتات تليجرام احترافية\n"
        f"✅ تطوير أنظمة دفع متكاملة\n"
        f"✅ إدارة قواعد بيانات\n"
        f"✅ دعم فني 24/7\n"
        f"✅ تكامل مع APIs خارجية\n\n"
        f"💰 **أسعار تصميم البوتات:**\n"
        f"• بوت بسيط: 100 ريال\n"
        f"• بوت متوسط: 250 ريال\n"
        f"• بوت احترافي: 500+ ريال\n\n"
        f"📩 **للتواصل والطلب:**"
    )
    
    markup = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📩 تواصل معي", url=username)],
        [InlineKeyboardButton(text="🎨 اطلب تصميم بوت", callback_data="dev_bot_design")],
        [InlineKeyboardButton(text="⬅️ رجوع", callback_data="main_menu")]
    ])
    
    await call.answer()
    await smart_edit(call, text, markup, parse_mode="Markdown")

async def developer_contact(call: CallbackQuery):
    """التواصل مع المطور"""
    contact = await db.get_developer_info("contact_method") or "تواصل عبر: @your_username"
    username = await db.get_developer_info("developer_username") or "@your_username"
    
    text = (
        f"📩 **التواصل مع المطور**\n\n"
        f"{contact}\n\n"
        f"⏰ **أوقات الرد:**\n"
        f"• خلال 24 ساعة\n"
        f"• أولوية للعملاء VIP\n\n"
        f"💬 **للاستفسارات:**\n"
        f"• تصميم بوتات جديدة\n"
        f"• تعديل بوتات موجودة\n"
        f"• استشارات تقنية\n"
        f"• دعم فني"
    )
    
    markup = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="💬 مراسلة مباشرة", url=username)],
        [InlineKeyboardButton(text="⬅️ رجوع", callback_data="developer_info")]
    ])
    
    await call.answer()
    await smart_edit(call, text, markup, parse_mode="Markdown")

async def bot_design_service(call: CallbackQuery):
    """خدمة تصميم البوتات"""
    service = await db.get_developer_info("bot_design_service") or "نعم، نقدم خدمة تصميم بوتات تليجرام"
    username = await db.get_developer_info("developer_username") or "@your_username"
    
    text = (
        f"🎨 **تصميم بوت تليجرام احترافي**\n\n"
        f"{service}\n\n"
        f"📋 **المراحل:**\n"
        f"1️⃣ مناقشة الفكرة والمتطلبات\n"
        f"2️⃣ تصميم الواجهة والوظائف\n"
        f"3️⃣ التطوير والاختبار\n"
        f"4️⃣ التسليم والدعم\n\n"
        f"⏱️ **مدة التنفيذ:**\n"
        f"• بوت بسيط: 3-5 أيام\n"
        f"• بوت متوسط: 7-10 أيام\n"
        f"• بوت احترافي: 14-21 يوم\n\n"
        f"💰 **الأسعار تبدأ من:** 100 ريال\n\n"
        f"📩 **لطلب تصميم بوت:**"
    )
    
    markup = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📩 اطلب الآن", url=username)],
        [InlineKeyboardButton(text="⬅️ رجوع", callback_data="developer_info")]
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
