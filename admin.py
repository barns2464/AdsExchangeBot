from aiogram import Bot, types, F
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, Message, InlineKeyboardMarkup, InlineKeyboardButton
from config import ADMIN_ID
import keyboards as kb
import database as db
import random

class AdminStates(StatesGroup):
    waiting_for_broadcast = State()
    waiting_for_giveaway_title = State()
    waiting_for_giveaway_prize = State()

# ================== لوحة التحكم ==================
async def cmd_admin(message: Message):
    """دخول لوحة التحكم"""
    if message.from_user.id != ADMIN_ID:
        return
    await message.answer("👑 لوحة تحكم المطور (النسر):", reply_markup=kb.admin_panel_keyboard())

# ================== الموافقة على المجموعات ==================
async def pending_groups(call: CallbackQuery):
    """عرض المجموعات المعلقة"""
    if call.data != "admin_pending_groups":
        return
    groups = await db.get_pending_groups()
    if not groups:
        await call.message.answer("لا توجد مجموعات جديدة.")
        return
    for chat_id, title in groups:
        markup = InlineKeyboardMarkup(inline_keyboard=[
            [
                InlineKeyboardButton(text="✅ قبول", callback_data=f"app_grp_{chat_id}"),
                InlineKeyboardButton(text="❌ رفض", callback_data=f"rej_grp_{chat_id}")
            ]
        ])
        await call.message.answer(
            f"مجموعة: {title}\nID: `{chat_id}`",
            reply_markup=markup,
            parse_mode="Markdown"
        )
    await call.answer()

async def approve_grp(call: CallbackQuery):
    """الموافقة على مجموعة"""
    if not call.data.startswith("app_grp_"):
        return
    chat_id = int(call.data.split("_")[2])
    await db.update_group_status(chat_id, 1)
    await call.message.edit_text("✅ تم القبول.")
    await call.answer()

# ================== إدارة الفعاليات (الجوائز) ==================
async def create_giveaway_start(call: CallbackQuery, state: FSMContext):
    """بدء إنشاء فعالية جديدة"""
    if call.data != "admin_create_giveaway":
        return
    await call.message.answer("أرسل اسم الفعالية (مثلاً: سحب على 50 ريال):")
    await state.set_state(AdminStates.waiting_for_giveaway_title)
    await call.answer()

async def process_giveaway_title(message: Message, state: FSMContext):
    """معالجة عنوان الفعالية"""
    current_state = await state.get_state()
    if current_state != AdminStates.waiting_for_giveaway_title:
        return
    await state.update_data(title=message.text)
    await message.answer("أرسل وصف الجائزة:")
    await state.set_state(AdminStates.waiting_for_giveaway_prize)

async def process_giveaway_prize(message: Message, state: FSMContext):
    """معالجة جائزة الفعالية"""
    current_state = await state.get_state()
    if current_state != AdminStates.waiting_for_giveaway_prize:
        return
    data = await state.get_data()
    await db.create_giveaway(data['title'], message.text)
    await message.answer("✅ تم إنشاء الفعالية بنجاح! يمكن للمستخدمين الآن المشاركة.")
    await state.clear()
