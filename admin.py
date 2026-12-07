from aiogram import Bot, types, F
from aiogram.filters import Command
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

@Command("admin")
async def cmd_admin(message: Message):
    if message.from_user.id != ADMIN_ID: return
    await message.answer("👑 لوحة تحكم المطور (النسر):", reply_markup=kb.admin_panel_keyboard())

# --- الموافقة على المجموعات ---
@F.data == "admin_pending_groups"
async def pending_groups(call: CallbackQuery):
    groups = await db.get_pending_groups()
    if not groups:
        await call.message.answer("لا توجد مجموعات جديدة.")
        return
    for chat_id, title in groups:
        markup = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="✅ قبول", callback_data=f"app_grp_{chat_id}"),
             InlineKeyboardButton(text="❌ رفض", callback_data=f"rej_grp_{chat_id}")]
        ])
        await call.message.answer(f"مجموعة: {title}\nID: `{chat_id}`", reply_markup=markup, parse_mode="Markdown")

@F.data.startswith("app_grp_")
async def approve_grp(call: CallbackQuery):
    await db.update_group_status(int(call.data.split("_")[2]), 1)
    await call.message.edit_text("✅ تم القبول.")

# --- إدارة الفعاليات (الجوائز) ---
@F.data == "admin_create_giveaway"
async def create_giveaway_start(call: CallbackQuery, state: FSMContext):
    await call.message.answer("أرسل اسم الفعالية (مثلاً: سحب على 50 ريال):")
    await state.set_state(AdminStates.waiting_for_giveaway_title)

@F.text
async def process_giveaway_title(message: Message, state: FSMContext):
    if await state.get_state() != AdminStates.waiting_for_giveaway_title: return
    await state.update_data(title=message.text)
    await message.answer("أرسل وصف الجائزة:")
    await state.set_state(AdminStates.waiting_for_giveaway_prize)

@F.text
async def process_giveaway_prize(message: Message, state: FSMContext):
    if await state.get_state() != AdminStates.waiting_for_giveaway_prize: return
    data = await state.get_data()
    await db.create_giveaway(data['title'], message.text)
    await message.answer("✅ تم إنشاء الفعالية بنجاح! يمكن للمستخدمين الآن المشاركة.")
    await state.clear()

# --- البث والإحصائيات (كما في السابق) ---