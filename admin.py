from aiogram import types, F
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, Message, InlineKeyboardMarkup, InlineKeyboardButton
from config import ADMIN_ID
import keyboards as kb
import database as db

class AdminStates(StatesGroup):
    waiting_for_broadcast = State()
    waiting_for_giveaway_title = State()
    waiting_for_giveaway_prize = State()
    waiting_for_vip_price = State()
    waiting_for_channel_link = State()
    waiting_for_auto_msg = State()
    waiting_for_points_rate = State()

# ================== الدخول للوحة ==================
async def cmd_admin(message: Message):
    if message.from_user.id != ADMIN_ID:
        return
    await message.answer(
        "👑 لوحة تحكم المطور (النسر):\n\nاختر اللوحة المطلوبة:",
        reply_markup=kb.main_panel_kb()
    )

# ================== التنقل بين اللوحات ==================
async def show_main_panel(call: CallbackQuery):
    await call.message.edit_text(
        "👑 لوحة تحكم المطور (النسر):\n\nاختر اللوحة المطلوبة:",
        reply_markup=kb.main_panel_kb()
    )
    await call.answer()

async def show_panel_1(call: CallbackQuery):
    await call.message.edit_text("🔹 اللوحة الأولى — الإدارة الأساسية", reply_markup=kb.panel_1_kb())
    await call.answer()

async def show_panel_2(call: CallbackQuery):
    await call.message.edit_text("🔹 اللوحة الثانية — الميزات التجارية", reply_markup=kb.panel_2_kb())
    await call.answer()

async def show_panel_3(call: CallbackQuery):
    await call.message.edit_text("🔹 اللوحة الثالثة — التحكم بالميزات", reply_markup=kb.panel_3_kb())
    await call.answer()

# ================================================================
# 🔹 اللوحة الأولى
# ================================================================
# 1) طلبات المجموعات
async def pending_groups(call: CallbackQuery):
    groups = await db.get_pending_groups()
    if not groups:
        await call.message.answer("ℹ️ لا توجد مجموعات معلقة.")
        await call.answer()
        return
    for chat_id, title in groups:
        markup = InlineKeyboardMarkup(inline_keyboard=[[
            InlineKeyboardButton(text="✅ قبول", callback_data=f"app_grp_{chat_id}"),
            InlineKeyboardButton(text="❌ رفض", callback_data=f"rej_grp_{chat_id}")
        ]])
        await call.message.answer(f"🏷️ {title}\n🆔 <code>{chat_id}</code>",
                                  reply_markup=markup, parse_mode="HTML")
    await call.answer()

async def approve_grp(call: CallbackQuery):
    chat_id = int(call.data.split("_")[2])
    await db.update_group_status(chat_id, 1)
    await call.message.edit_text(f"✅ تم قبول المجموعة {chat_id}.")
    await call.answer()

async def reject_grp(call: CallbackQuery):
    chat_id = int(call.data.split("_")[2])
    await db.update_group_status(chat_id, 0)
    await call.message.edit_text(f"❌ تم رفض المجموعة {chat_id}.")
    await call.answer()

# 2) طلبات الإعلانات
async def pending_ads(call: CallbackQuery):
    ads = await db.get_pending_ads()
    if not ads:
        await call.message.answer("ℹ️ لا توجد إعلانات معلقة.")
        await call.answer()
        return
    for ad_id, text in ads:
        markup = InlineKeyboardMarkup(inline_keyboard=[[
            InlineKeyboardButton(text="✅ نشر", callback_data=f"app_ad_{ad_id}"),
            InlineKeyboardButton(text="❌ رفض", callback_data=f"rej_ad_{ad_id}")
        ]])
        await call.message.answer(f"📝 إعلان #{ad_id}:\n{text}", reply_markup=markup)
    await call.answer()

async def approve_ad(call: CallbackQuery):
    ad_id = int(call.data.split("_")[2])
    await db.update_ad_status(ad_id, "approved")
    await call.message.edit_text(f"✅ تم نشر الإعلان #{ad_id}.")
    await call.answer()

async def reject_ad(call: CallbackQuery):
    ad_id = int(call.data.split("_")[2])
    await db.update_ad_status(ad_id, "rejected")
    await call.message.edit_text(f"❌ تم رفض الإعلان #{ad_id}.")
    await call.answer()

# 3) الإحصائيات
async def show_stats(call: CallbackQuery):
    s = await db.get_bot_stats()
    text = (
        "📊 إحصائيات البوت\n\n"
        f"👥 المستخدمون: {s.get('users', 0)}\n"
        f"🏷️ المجموعات: {s.get('groups', 0)}\n"
        f"📢 الإعلانات: {s.get('ads', 0)}\n"
        f"💰 الأرباح: {s.get('earnings', 0)} ريال\n"
        f"🎁 الفعاليات: {s.get('giveaways', 0)}"
    )
    await call.message.edit_text(text, reply_markup=kb.back_to_panel_kb(1))
    await call.answer()

# ================================================================
# 🔹 اللوحة الثانية
# ================================================================
# 4) باقات VIP
async def vip_packages(call: CallbackQuery):
    packages = await db.get_vip_packages()
    lines = ["💼 باقات الرعاية (VIP):\n"]
    rows = []
    for pkg in packages:
        lines.append(f"• {pkg['name']}: {pkg['price']} ريال")
        rows.append([InlineKeyboardButton(text=f"✏️ {pkg['name']}", callback_data=f"edit_vip_{pkg['name']}")])
    rows.append([InlineKeyboardButton(text="⬅️ رجوع", callback_data="panel_2")])
    await call.message.edit_text("\n".join(lines), reply_markup=InlineKeyboardMarkup(inline_keyboard=rows))
    await call.answer()

async def set_vip_price(call: CallbackQuery, state: FSMContext):
    pkg_name = call.data.split("_", 2)[2]
    await state.update_data(vip_pkg=pkg_name)
    await call.message.answer(f"أدخل السعر الجديد لـ {pkg_name} (ريال):")
    await state.set_state(AdminStates.waiting_for_vip_price)
    await call.answer()

async def process_vip_price(message: Message, state: FSMContext):
    data = await state.get_data()
    try:
        price = float(message.text)
    except ValueError:
        await message.answer("❌ أدخل رقماً صحيحاً.")
        return
    await db.set_vip_price(data['vip_pkg'], price)
    await message.answer(f"✅ تم تحديث سعر {data['vip_pkg']} إلى {price} ريال.",
                         reply_markup=kb.back_to_panel_kb(2))
    await state.clear()

# 5) قنوات الاشتراك الإجباري
async def required_channels(call: CallbackQuery):
    channels = await db.get_required_channels()
    lines = ["🔗 قنوات الاشتراك الإجباري:\n"]
    rows = []
    if channels:
        for ch in channels:
            lines.append(f"• {ch['title']}")
            rows.append([InlineKeyboardButton(text=f"❌ حذف {ch['title']}", callback_data=f"del_ch_{ch['id']}")])
    else:
        lines.append("ℹ️ لا توجد قنوات.")
    rows.append([InlineKeyboardButton(text="➕ إضافة قناة", callback_data="add_channel")])
    rows.append([InlineKeyboardButton(text="⬅️ رجوع", callback_data="panel_2")])
    await call.message.edit_text("\n".join(lines), reply_markup=InlineKeyboardMarkup(inline_keyboard=rows))
    await call.answer()

async def add_channel_start(call: CallbackQuery, state: FSMContext):
    await call.message.answer("أرسل رابط القناة أو @username:")
    await state.set_state(AdminStates.waiting_for_channel_link)
    await call.answer()

async def process_channel_link(message: Message, state: FSMContext):
    await db.add_required_channel(message.text)
    await message.answer("✅ تم إضافة القناة.", reply_markup=kb.back_to_panel_kb(2))
    await state.clear()

async def delete_channel(call: CallbackQuery):
    ch_id = int(call.data.split("_")[2])
    await db.remove_required_channel(ch_id)
    await call.message.edit_text("✅ تم حذف القناة.")
    await call.answer()

# 6) إنشاء فعالية
async def create_giveaway_start(call: CallbackQuery, state: FSMContext):
    await call.message.answer("أرسل اسم الفعالية:")
    await state.set_state(AdminStates.waiting_for_giveaway_title)
    await call.answer()

async def process_giveaway_title(message: Message, state: FSMContext):
    await state.update_data(title=message.text)
    await message.answer("أرسل وصف الجائزة:")
    await state.set_state(AdminStates.waiting_for_giveaway_prize)

async def process_giveaway_prize(message: Message, state: FSMContext):
    data = await state.get_data()
    await db.create_giveaway(data['title'], message.text)
    await message.answer("✅ تم إنشاء الفعالية بنجاح!", reply_markup=kb.back_to_panel_kb(2))
    await state.clear()

# 7) بث رسالة
async def broadcast_start(call: CallbackQuery, state: FSMContext):
    await call.message.answer("📢 أرسل الرسالة للبث (أو /cancel):")
    await state.set_state(AdminStates.waiting_for_broadcast)
    await call.answer()

async def process_broadcast(message: Message, state: FSMContext):
    if message.text == "/cancel":
        await message.answer("ℹ️ تم إلغاء البث.")
        await state.clear()
        return
    await state.clear()
    status = await message.answer("⏳ جاري الإرسال...")
    users = await db.get_all_users()
    ok, fail = 0, 0
    for uid in users:
        try:
            await message.copy_to(uid)
            ok += 1
        except Exception:
            fail += 1
    await status.edit_text(f"✅ اكتمل البث!\n📤 وصلت: {ok}\n⚠️ فشلت: {fail}")

# ================================================================
# 🔹 اللوحة الثالثة
# ================================================================
# 8) إعدادات الحماية
async def spam_settings(call: CallbackQuery):
    on = await db.get_setting("spam_protection", 1)
    text = (
        "🛡️ إعدادات الحماية\n\n"
        f"🚫 منع السبام: {'✅ مفعّل' if on else '❌ معطّل'}\n"
        "⏱️ الحد: 5 رسائل / 10 ثوانٍ\n"
        "🔒 حماية الطرد: ✅"
    )
    markup = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔄 تبديل السبام", callback_data="spam_toggle")],
        [InlineKeyboardButton(text="⬅️ رجوع", callback_data="panel_3")]
    ])
    await call.message.edit_text(text, reply_markup=markup)
    await call.answer()

async def spam_toggle(call: CallbackQuery):
    current = await db.get_setting("spam_protection", 1)
    new_val = 0 if current else 1
    await db.set_setting("spam_protection", new_val)
    await call.message.edit_text(
        f"🛡️ منع السبام: {'✅ مفعّل' if new_val else '❌ معطّل'}",
        reply_markup=kb.back_to_panel_kb(3)
    )
    await call.answer()

# 9) الرسائل التلقائية
async def auto_messages(call: CallbackQuery):
    msgs = await db.get_auto_messages()
    lines = ["📝 الرسائل التلقائية:\n"]
    rows = []
    for key, value in msgs.items():
        lines.append(f"• {key}: {value[:35]}...")
        rows.append([InlineKeyboardButton(text=f"✏️ {key}", callback_data=f"edit_msg_{key}")])
    rows.append([InlineKeyboardButton(text="⬅️ رجوع", callback_data="panel_3")])
    await call.message.edit_text("\n".join(lines), reply_markup=InlineKeyboardMarkup(inline_keyboard=rows))
    await call.answer()

async def edit_auto_msg(call: CallbackQuery, state: FSMContext):
    key = call.data.split("_", 2)[2]
    await state.update_data(msg_key=key)
    await call.message.answer(f"أدخل النص الجديد لـ {key}:")
    await state.set_state(AdminStates.waiting_for_auto_msg)
    await call.answer()

async def process_auto_msg(message: Message, state: FSMContext):
    data = await state.get_data()
    await db.set_auto_message(data['msg_key'], message.text)
    await message.answer("✅ تم التحديث.", reply_markup=kb.back_to_panel_kb(3))
    await state.clear()

# 10) النقاط والعمولات
async def points_settings(call: CallbackQuery):
    rate = await db.get_setting("points_rate", 10)
    comm = await db.get_setting("commission", 10)
    text = (
        "⭐ إعدادات النقاط والعمولات\n\n"
        f"🎯 النقاط/إعلان: {rate}\n"
        f"💰 عمولة البوت: {comm}%\n"
        f"🎁 حد السحب: 100 نقطة"
    )
    markup = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✏️ النقاط", callback_data="edit_points_rate")],
        [InlineKeyboardButton(text="✏️ العمولة", callback_data="edit_commission")],
        [InlineKeyboardButton(text="⬅️ رجوع", callback_data="panel_3")]
    ])
    await call.message.edit_text(text, reply_markup=markup)
    await call.answer()

async def edit_points_rate(call: CallbackQuery, state: FSMContext):
    await state.update_data(setting="points_rate")
    await call.message.answer("أدخل قيمة النقاط الجديدة:")
    await state.set_state(AdminStates.waiting_for_points_rate)
    await call.answer()

async def edit_commission(call: CallbackQuery, state: FSMContext):
    await state.update_data(setting="commission")
    await call.message.answer("أدخل نسبة العمولة (%):")
    await state.set_state(AdminStates.waiting_for_points_rate)
    await call.answer()

async def process_points_setting(message: Message, state: FSMContext):
    data = await state.get_data()
    try:
        value = int(message.text)
    except ValueError:
        await message.answer("❌ رقم صحيح فقط.")
        return
    await db.set_setting(data['setting'], value)
    await message.answer(f"✅ تم تحديث {data['setting']}.", reply_markup=kb.back_to_panel_kb(3))
    await state.clear()
