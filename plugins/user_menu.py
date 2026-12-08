"""
🦅 Plugin: قائمة المستخدم
يتحكم في: /start, /balance, الأزرار الرئيسية
"""

from datetime import datetime
from aiogram import F
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton, PreCheckoutQuery
from aiogram.fsm.context import FSMContext
import database as db
import keyboards as kb
from config import ADMIN_ID
from plugins.common import (
    UserStates, check_subscription, send_subscription_message,
    check_spam, smart_edit, smart_step, notify_user
)

def setup(dp, bot, scheduler):
    """تسجيل handlers هذا plugin"""
    
    # الأوامر المباشرة
    dp.message.register(cmd_start, F.text == "/start")
    dp.message.register(show_balance_command, F.text == "/balance")
    
    # Callbacks المستخدم
    dp.callback_query.register(show_main_menu, F.data == "main_menu")
    dp.callback_query.register(show_balance, F.data == "show_balance")
    dp.callback_query.register(invite_friends, F.data == "invite_friends")
    dp.callback_query.register(daily_quests, F.data == "daily_quests")
    dp.callback_query.register(complete_quest_handler, F.data.startswith("complete_quest_"))
    dp.callback_query.register(my_badge, F.data == "my_badge")
    dp.callback_query.register(show_giveaways, F.data == "show_giveaways")
    dp.callback_query.register(cb_join_giveaway, F.data.startswith("join_giveaway_"))
    dp.callback_query.register(check_subscription_callback, F.data == "check_sub")
    
    # الدفع
    dp.pre_checkout_query.register(pre_checkout)
    dp.message.register(successful_payment, F.successful_payment)

# ================================================================
# 🚀 /start — أمر البداية
# ================================================================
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
    
    if not check_spam(user_id):
        await message.answer("⚠️ تم إيقافك مؤقتاً.")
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

# ================================================================
# 🔙 زر الرجوع
# ================================================================
async def show_main_menu(call: CallbackQuery):
    await call.answer()
    user_id = call.from_user.id
    balance, is_vip, points = await db.get_user(user_id)
    text = f"📋 **القائمة الرئيسية**\n\n💰 الرصيد: {balance} ريال\n⭐ النقاط: {points}"
    await smart_edit(call, text, kb.main_user_keyboard(), parse_mode="Markdown")

# ================================================================
# 💳 عرض الرصيد
# ================================================================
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

# ================================================================
# 👥 دعوة الأصدقاء
# ================================================================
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

# ================================================================
# 📋 المهام اليومية
# ================================================================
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

async def complete_quest_handler(call: CallbackQuery):
    user_id = call.from_user.id
    quest_type = call.data.split("_", 2)[2]
    completed, points = await db.complete_quest(user_id, quest_type)
    
    if completed:
        await call.answer(f"✅ +{points} نقطة", show_alert=True)
    else:
        await call.answer("⚠️ مكتملة اليوم", show_alert=True)
    
    await daily_quests(call)

# ================================================================
# 🏅 أوسمتي
# ================================================================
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
    
    text = f"🏅 **وسامك:** {badge_info['emoji']} {badge_info['name']}\n\n📊 النقاط: {total_earned}\n"
    if next_badge:
        remaining = max(0, next_badge['min'] - total_earned)
        text += f"\n🎯 التالي: {next_badge['emoji']} {next_badge['name']}\n📈 المتبقي: {remaining}"
    
    markup = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="⬅️ رجوع", callback_data="main_menu")]
    ])
    
    await call.answer()
    await smart_edit(call, text, markup, parse_mode="Markdown")

# ================================================================
# 🎁 السحوبات
# ================================================================
async def show_giveaways(call: CallbackQuery):
    giveaways = await db.get_active_giveaways()
    if not giveaways:
        await call.answer()
        await smart_edit(call, "🎁 لا توجد فعاليات.", kb.main_user_keyboard())
        return
    
    text = "🎁 الفعاليات النشطة:\n\n"
    buttons = []
    for g_id, title, prize in giveaways:
        text += f"🏆 {title}\n🎁 الجائزة: {prize}\n\n"
        buttons.append([InlineKeyboardButton(text="🎯 مشاركة (50 نقطة)", callback_data=f"join_giveaway_{g_id}")])
    buttons.append([InlineKeyboardButton(text="⬅️ رجوع", callback_data="main_menu")])
    
    await call.answer()
    await smart_edit(call, text, InlineKeyboardMarkup(inline_keyboard=buttons), parse_mode="Markdown")

async def cb_join_giveaway(call: CallbackQuery):
    user_id = call.from_user.id
    parts = call.data.split("_")
    if len(parts) < 3:
        await call.answer("❌ خطأ", show_alert=True)
        return
    try:
        giveaway_id = int(parts[2])
    except ValueError:
        await call.answer("❌ خطأ", show_alert=True)
        return
    
    if not await check_subscription(user_id, call.bot):
        await send_subscription_message(call.message)
        await call.answer()
        return
    
    success = await db.spend_points(user_id, 50, "مشاركة في سحب")
    if not success:
        await call.answer("⚠️ تحتاج 50 نقطة!", show_alert=True)
        return
    
    try:
        await db.join_giveaway(giveaway_id, user_id)
        await call.message.answer("✅ تم تسجيلك! حظاً موفقاً 🎉")
    except Exception:
        await call.answer("⚠️ مسجل بالفعل", show_alert=True)
    await call.answer()

# ================================================================
# ✅ التحقق من الاشتراك
# ================================================================
async def check_subscription_callback(call: CallbackQuery):
    user_id = call.from_user.id
    if await check_subscription(user_id, call.bot):
        await call.message.delete()
        await db.complete_quest(user_id, 'subscribe_channel')
        balance, is_vip, points = await db.get_user(user_id)
        await call.message.answer(
            f"✅ تم التحقق!\n\n💰 {balance} ريال | ⭐ {points} نقطة",
            reply_markup=kb.main_user_keyboard()
        )
    else:
        await call.answer("⚠️ لم تشترك!", show_alert=True)

# ================================================================
# 💳 الدفع
# ================================================================
async def pre_checkout(pre_checkout_query: PreCheckoutQuery):
    await pre_checkout_query.answer(ok=True)

async def successful_payment(message: Message):
    user_id = message.from_user.id
    amount = message.successful_payment.total_amount / 100
    await db.add_balance(user_id, amount)
    await db.add_payment(user_id, amount, "payment")
    await message.answer(f"✅ تم الدفع!\n💰 +{amount} ريال")
