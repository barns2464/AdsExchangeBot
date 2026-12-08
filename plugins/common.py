"""
🦅 دوال مشتركة لكل الـ plugins
"""

import time
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
import database as db

# ================================================================
# 📌 States المستخدم
# ================================================================
class UserStates(StatesGroup):
    waiting_for_ad_link = State()
    waiting_for_ad_text = State()
    waiting_for_group_link = State()
    waiting_for_payment_proof = State()
    waiting_commercial_content = State()
    waiting_commercial_audience = State()
    waiting_commercial_coupon = State()
    waiting_commercial_payment = State()
    waiting_exchange_channel = State()
    waiting_exchange_ad_text = State()
    waiting_exchange_verification = State()

# ================================================================
# 📌 States الإدارة
# ================================================================
class AdminStates(StatesGroup):
    waiting_for_broadcast = State()
    waiting_for_broadcast_time = State()
    waiting_for_broadcast_target = State()
    waiting_for_giveaway_title = State()
    waiting_for_giveaway_prize = State()
    waiting_for_vip_price = State()
    waiting_for_channel_link = State()
    waiting_for_auto_msg = State()
    waiting_for_points_rate = State()
    waiting_for_payment_amount = State()
    waiting_for_dev_name = State()
    waiting_for_dev_username = State()
    waiting_for_dev_bio = State()
    waiting_for_dev_service = State()
    waiting_for_coupon_code = State()
    waiting_for_coupon_discount = State()

# ================================================================
# 🛡️ حماية السبام
# ================================================================
spam_tracker = {}

def check_spam(user_id: int) -> bool:
    now = time.time()
    if user_id not in spam_tracker:
        spam_tracker[user_id] = []
    spam_tracker[user_id] = [t for t in spam_tracker[user_id] if now - t < 10]
    if len(spam_tracker[user_id]) >= 5:
        return False
    spam_tracker[user_id].append(now)
    return True

# ================================================================
# 🔐 التحقق من الاشتراك الإجباري
# ================================================================
async def check_subscription(user_id: int, bot) -> bool:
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
        "⚠️ يجب الاشتراك في القنوات التالية:\n\n" +
        "\n".join([f"• {link}" for _, link in channels]),
        reply_markup=InlineKeyboardMarkup(inline_keyboard=buttons)
    )

# ================================================================
# ✏️ دوال ذكية للتعديل
# ================================================================
async def smart_edit(call, text, reply_markup=None, parse_mode=None):
    """تعدل الرسالة في مكانها، وإذا فشلت ترسل جديدة"""
    try:
        await call.message.edit_text(text, reply_markup=reply_markup, parse_mode=parse_mode)
    except Exception:
        await call.message.answer(text, reply_markup=reply_markup, parse_mode=parse_mode)

async def smart_step(message: Message, state: FSMContext, text, reply_markup=None, parse_mode=None):
    """تحذف الرسالة السابقة وترسل جديدة في مكانها"""
    data = await state.get_data()
    last_msg_id = data.get('last_message_id')
    if last_msg_id:
        try:
            await message.bot.delete_message(message.chat.id, last_msg_id)
        except Exception:
            pass
    new_msg = await message.answer(text, reply_markup=reply_markup, parse_mode=parse_mode)
    await state.update_data(last_message_id=new_msg.message_id)
    return new_msg

# ================================================================
# 🔔 نظام الإشعارات
# ================================================================
async def notify_user(bot, user_id, title, message, buttons=None):
    try:
        text = f"🔔 **{title}**\n\n{message}"
        await bot.send_message(user_id, text, reply_markup=buttons, parse_mode="Markdown")
        return True
    except Exception:
        return False

async def notify_admin(bot, admin_id, title, message, buttons=None):
    try:
        text = f"⚠️ **{title}**\n\n{message}"
        await bot.send_message(admin_id, text, reply_markup=buttons, parse_mode="Markdown")
        return True
    except Exception:
        return False
