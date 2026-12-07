from aiogram import types, F
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, Message, InlineKeyboardMarkup, InlineKeyboardButton
from config import ADMIN_ID
import keyboards as kb
import database as db
from datetime import datetime, timedelta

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
    # 🆕 حالات جديدة
    waiting_for_dev_name = State()
    waiting_for_dev_username = State()
    waiting_for_dev_bio = State()
    waiting_for_dev_service = State()
    waiting_for_coupon_code = State()
    waiting_for_coupon_discount = State()

# ================================================================
# 🆕 دالة ذكية: تعديل في المكان، وإذا فشل ترسل جديدة
# ================================================================
async def smart_edit(call, text, reply_markup=None, parse_mode=None):
    """تعدل الرسالة في مكانها، وإذا فشلت ترسل رسالة جديدة"""
    try:
        await call.message.edit_text(text, reply_markup=reply_markup, parse_mode=parse_mode)
    except Exception:
        await call.message.answer(text, reply_markup=reply_markup, parse_mode=parse_mode)

# ================================================================
# 🆕🆕🆕 نظام الإشعارات الذكي
# ================================================================
async def notify_user(bot, user_id, title, message, buttons=None):
    """إرسال إشعار للمستخدم"""
    try:
        text = f"🔔 **{title}**\n\n{message}"
        await bot.send_message(
            user_id,
            text,
            reply_markup=buttons,
            parse_mode="Markdown"
        )
        return True
    except Exception:
        return False

async def notify_admin(bot, title, message, buttons=None):
    """إرسال إشعار للأدمن"""
    try:
        text = f"⚠️ **{title}**\n\n{message}"
        await bot.send_message(
            ADMIN_ID,
            text,
            reply_markup=buttons,
            parse_mode="Markdown"
        )
        return True
    except Exception:
        return False

# ================== إشعارات جاهزة ==================
async def notify_ad_approved(bot, user_id, ad_id):
    await notify_user(bot, user_id, "✅ إعلانك تم قبوله", 
                     f"🆔 رقم الإعلان: #{ad_id}\n\n📢 تم بثه في القنوات المقبولة\n\n⭐ مكافأة: +10 نقاط")

async def notify_ad_rejected(bot, user_id, ad_id, reason="لا يناسب سياسة البوت"):
    await notify_user(bot, user_id, "❌ إعلانك تم رفضه",
                     f"🆔 رقم الإعلان: #{ad_id}\n\n📝 السبب: {reason}\n\n💡 يمكنك إرسال إعلان جديد")

async def notify_commercial_active(bot, user_id, ad_id, channels_count):
    await notify_user(bot, user_id, "📢 إعلانك التجاري نشط!",
                     f"🆔 رقم الإعلان: #{ad_id}\n\n"
                     f"📊 تم النشر في {channels_count} قناة\n"
                     f"👁️ تابع الإحصائيات من /balance")

async def notify_exchange_verified(bot, user_id, points, channel_size):
    await notify_user(bot, user_id, "🔄 تم قبول تبادل المتابعين!",
                     f"⭐ حصلت على {points} نقطة\n\n"
                     f"📊 قناتك: {channel_size} مشترك\n"
                     f"⏰ إعلانك سيُنشر في الدفعة القادمة")

async def notify_new_referral(bot, referrer_id, new_user_id):
    points = await db.get_setting("points_per_referral", 20)
    await notify_user(bot, referrer_id, "🎉 صديق جديد انضم!",
                     f"👤 المستخدم: {new_user_id}\n"
                     f"⭐ مكافأتك: +{points} نقطة\n\n"
                     f"📊 تابع إحصائياتك من دعوة الأصدقاء")

async def notify_giveaway_winner(bot, user_id, giveaway_title, prize):
    await notify_user(bot, user_id, "🏆 مبروك الفوز!",
                     f"🎁 الفعالية: {giveaway_title}\n"
                     f"💰 الجائزة: {prize}\n\n"
                     f"📩 تواصل مع المطور لاستلام الجائزة")

async def notify_badge_earned(bot, user_id, badge_name, badge_emoji):
    await notify_user(bot, user_id, "🏅 ترقية وسام!",
                     f"🎖️ وسامك الجديد: {badge_emoji} {badge_name}\n\n"
                     f"🎉 استمر في التفاعل للوصول للوسام التالي")

async def notify_new_group_request(bot, chat_id, title, chat_type):
    icon = "📢" if chat_type == "channel" else "👥"
    await notify_admin(bot, "🆕 طلب انضمام جديد",
                      f"{icon} {title}\n🆔 {chat_id}\n\n"
                      f"راجع الطلب من /admin")

# ================================================================
# 🆕🆕🆕 دالة اختبار الأزرار
# ================================================================
async def test_buttons(message: Message):
    """اختبار كل الأزرار"""
    if message.from_user.id != ADMIN_ID:
        return
    await message.answer(
        "🧪 **اختبار الأزرار**\n\n"
        "اضغط كل زر وأخبرني ماذا حدث:",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="1️⃣ دعوة صديق", callback_data="invite_friends"),
             InlineKeyboardButton(text="2️⃣ المطور", callback_data="developer_info")],
            [InlineKeyboardButton(text="3️⃣ إعلان تجاري", callback_data="commercial_ad"),
             InlineKeyboardButton(text="4️⃣ تبادل", callback_data="exchange_ad")],
            [InlineKeyboardButton(text="5️⃣ مهام", callback_data="daily_quests"),
             InlineKeyboardButton(text="6️⃣ وسام", callback_data="my_badge")],
            [InlineKeyboardButton(text="7️⃣ رصيد", callback_data="show_balance"),
             InlineKeyboardButton(text="8️⃣ سحوبات", callback_data="show_giveaways")]
        ]),
        parse_mode="Markdown"
    )

# ================== الدخول للوحة ==================
async def cmd_admin(message: Message):
    if message.from_user.id != ADMIN_ID:
        return
    await message.answer(
        "👑 **لوحة تحكم المطور (النسر)**\n\n"
        "🎛️ اختر اللوحة المطلوبة:",
        reply_markup=kb.main_panel_kb(),
        parse_mode="Markdown"
    )

# ================== التنقل بين اللوحات ==================
async def show_main_panel(call: CallbackQuery):
    await call.answer()
    await smart_edit(
        call,
        "👑 **لوحة تحكم المطور (النسر)**\n\n🎛️ اختر اللوحة المطلوبة:",
        kb.main_panel_kb(),
        parse_mode="Markdown"
    )

async def show_panel_1(call: CallbackQuery):
    await call.answer()
    await smart_edit(
        call,
        "🔹 **اللوحة الأولى — الإدارة الأساسية**\n\n📋 إدارة المجموعات والإعلانات والإحصائيات",
        kb.panel_1_kb(),
        parse_mode="Markdown"
    )

async def show_panel_2(call: CallbackQuery):
    await call.answer()
    await smart_edit(
        call,
        "🔹 **اللوحة الثانية — الميزات التجارية**\n\n💼 VIP | قنوات | فعاليات | بث",
        kb.panel_2_kb(),
        parse_mode="Markdown"
    )

async def show_panel_3(call: CallbackQuery):
    await call.answer()
    await smart_edit(
        call,
        "🔹 **اللوحة الثالثة — التحكم بالميزات**\n\n🛡️ حماية | رسائل | نقاط | مطور",
        kb.panel_3_kb(),
        parse_mode="Markdown"
    )

async def show_panel_4(call: CallbackQuery):
    await call.answer()
    await smart_edit(
        call,
        "🔹 **اللوحة الرابعة — نظام النقاط والدفع**\n\n💰 نقاط | إحالة | متصدرين | دفع",
        kb.panel_4_kb(),
        parse_mode="Markdown"
    )

# ================================================================
# 🔹 اللوحة الأولى — الإدارة الأساسية
# ================================================================
async def pending_groups(call: CallbackQuery):
    await call.answer()
    groups = await db.get_pending_groups()
    if not groups:
        await smart_edit(
            call,
            "ℹ️ لا توجد طلبات معلقة.",
            kb.back_to_panel_kb(1)
        )
        return
    
    channels = [g for g in groups if len(g) >= 3 and g[2] == "channel"]
    grps = [g for g in groups if len(g) < 3 or (len(g) >= 3 and g[2] != "channel")]
    
    title_parts = []
    if channels:
        title_parts.append(f"📢 القنوات المعلقة: {len(channels)}")
    if grps:
        title_parts.append(f"👥 المجموعات المعلقة: {len(grps)}")
    
    await smart_edit(
        call,
        f"📋 **طلبات الانضمام**\n\n" + "\n".join(title_parts) + "\n\n⬇️ التفاصيل أدناه:",
        kb.back_to_panel_kb(1),
        parse_mode="Markdown"
    )
    
    if channels:
        for row in channels:
            chat_id = row[0]
            title = row[1]
            username = row[3] if len(row) > 3 else None
            markup = InlineKeyboardMarkup(inline_keyboard=[[
                InlineKeyboardButton(text="✅ قبول", callback_data=f"app_grp_{chat_id}"),
                InlineKeyboardButton(text="❌ رفض", callback_data=f"rej_grp_{chat_id}")
            ]])
            await call.message.answer(
                f"📢 **{title}**\n🔗 @{username or 'لا يوجد'}\n🆔 <code>{chat_id}</code>",
                reply_markup=markup, parse_mode="HTML"
            )
    
    if grps:
        for row in grps:
            chat_id = row[0]
            title = row[1]
            username = row[3] if len(row) > 3 else None
            markup = InlineKeyboardMarkup(inline_keyboard=[[
                InlineKeyboardButton(text="✅ قبول", callback_data=f"app_grp_{chat_id}"),
                InlineKeyboardButton(text="❌ رفض", callback_data=f"rej_grp_{chat_id}")
            ]])
            await call.message.answer(
                f"👥 **{title}**\n🔗 @{username or 'لا يوجد'}\n🆔 <code>{chat_id}</code>",
                reply_markup=markup, parse_mode="HTML"
            )

async def approve_grp(call: CallbackQuery):
    await call.answer()
    chat_id = int(call.data.split("_")[2])
    await db.update_group_status(chat_id, 1)
    
    try:
        chat = await call.bot.get_chat(chat_id)
        icon = "📢" if chat.type == "channel" else "👥"
        
        # ✅ إشعار صاحب القناة
        c = await db.get_conn()
        cur = await c.execute("SELECT owner_id FROM groups WHERE chat_id = ?", (chat_id,))
        row = await cur.fetchone()
        if row and row[0]:
            await notify_user(call.bot, row[0], "✅ تم قبول قناتك!",
                            f"{icon} {chat.title}\n\n"
                            f"🎉 الآن يمكنك استخدام تبادل المتابعين والإعلانات")
        
        await call.message.answer(f"✅ تم قبول {icon} {chat.title}")
    except Exception:
        await call.message.answer(f"✅ تم قبول الشات {chat_id}")

async def reject_grp(call: CallbackQuery):
    await call.answer()
    chat_id = int(call.data.split("_")[2])
    await db.update_group_status(chat_id, 2)
    await call.message.answer(f"❌ تم رفض الشات {chat_id}")

async def pending_ads(call: CallbackQuery):
    await call.answer()
    ads = await db.get_pending_ads()
    if not ads:
        await smart_edit(
            call,
            "ℹ️ لا توجد إعلانات معلقة.",
            kb.back_to_panel_kb(1)
        )
        return
    
    await smart_edit(
        call,
        f"📝 **طلبات الإعلانات ({len(ads)})**\n\n⬇️ التفاصيل أدناه:",
        kb.back_to_panel_kb(1),
        parse_mode="Markdown"
    )
    
    for ad_id, text in ads:
        markup = InlineKeyboardMarkup(inline_keyboard=[
            [
                InlineKeyboardButton(text="⏰ جدولة بث", callback_data=f"schedule_ad_{ad_id}"),
                InlineKeyboardButton(text="📢 بث فوري", callback_data=f"broadcast_now_{ad_id}")
            ],
            [
                InlineKeyboardButton(text="✅ قبول فقط", callback_data=f"app_ad_{ad_id}"),
                InlineKeyboardButton(text="❌ رفض", callback_data=f"rej_ad_{ad_id}")
            ]
        ])
        await call.message.answer(
            f"📝 **إعلان #{ad_id}**\n\n{text[:200]}{'...' if len(text) > 200 else ''}",
            reply_markup=markup, parse_mode="Markdown"
        )

async def approve_ad(call: CallbackQuery):
    await call.answer()
    ad_id = int(call.data.split("_")[2])
    
    # جلب بيانات الإعلان
    ad = await db.get_ad_by_id(ad_id)
    await db.update_ad_status(ad_id, 1)
    
    # ✅ إرسال إشعار لصاحب الإعلان
    if ad:
        await notify_ad_approved(call.bot, ad['user_id'], ad_id)
    
    await call.message.answer(f"✅ تم قبول الإعلان #{ad_id} وإشعار المستخدم")

async def reject_ad(call: CallbackQuery):
    await call.answer()
    ad_id = int(call.data.split("_")[2])
    
    ad = await db.get_ad_by_id(ad_id)
    await db.update_ad_status(ad_id, 2)
    
    if ad:
        await notify_ad_rejected(call.bot, ad['user_id'], ad_id)
    
    await call.message.answer(f"❌ تم رفض الإعلان #{ad_id} وإشعار المستخدم")

# ================== جدولة البث ==================
async def schedule_ad(call: CallbackQuery, state: FSMContext):
    await call.answer()
    ad_id = int(call.data.split("_")[2])
    await state.update_data(ad_id=ad_id)
    
    markup = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="⏰ بعد ساعة", callback_data=f"sch_time_{ad_id}_1h")],
        [InlineKeyboardButton(text="⏰ بعد 6 ساعات", callback_data=f"sch_time_{ad_id}_6h")],
        [InlineKeyboardButton(text="⏰ بعد 12 ساعة", callback_data=f"sch_time_{ad_id}_12h")],
        [InlineKeyboardButton(text="⏰ بعد يوم", callback_data=f"sch_time_{ad_id}_24h")],
        [InlineKeyboardButton(text="✏️ وقت مخصص", callback_data=f"sch_time_{ad_id}_custom")],
        [InlineKeyboardButton(text="⬅️ رجوع", callback_data="panel_1")]
    ])
    
    await smart_edit(
        call,
        "⏰ **اختر موعد البث:**\n\n"
        "📅 التاريخ والوقت بصيغة: YYYY-MM-DD HH:MM\n"
        "مثال: 2026-12-10 20:00",
        markup,
        parse_mode="Markdown"
    )

async def schedule_time_selected(call: CallbackQuery, state: FSMContext):
    await call.answer()
    parts = call.data.split("_")
    ad_id = int(parts[2])
    time_key = parts[3]
    
    await state.update_data(ad_id=ad_id, time_key=time_key)
    
    if time_key == "custom":
        await call.message.answer(
            "📅 أرسل الوقت بصيغة:\n`YYYY-MM-DD HH:MM`\n\nمثال: `2026-12-10 20:00`",
            parse_mode="Markdown"
        )
        await state.set_state(AdminStates.waiting_for_broadcast_time)
    else:
        times = {
            '1h': (datetime.now() + timedelta(hours=1)).strftime("%Y-%m-%d %H:%M"),
            '6h': (datetime.now() + timedelta(hours=6)).strftime("%Y-%m-%d %H:%M"),
            '12h': (datetime.now() + timedelta(hours=12)).strftime("%Y-%m-%d %H:%M"),
            '24h': (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d %H:%M")
        }
        scheduled_time = times[time_key]
        await state.update_data(scheduled_time=scheduled_time)
        await show_broadcast_target_options(call, state)

async def process_broadcast_time(message: Message, state: FSMContext):
    try:
        scheduled_time = datetime.strptime(message.text.strip(), "%Y-%m-%d %H:%M").strftime("%Y-%m-%d %H:%M")
    except ValueError:
        await message.answer("❌ صيغة خاطئة! استخدم: YYYY-MM-DD HH:MM")
        return
    
    await state.update_data(scheduled_time=scheduled_time)
    await show_broadcast_target_options(message, state, is_callback=False)

async def show_broadcast_target_options(obj, state, is_callback=True):
    data = await state.get_data()
    ad_id = data.get('ad_id')
    scheduled_time = data.get('scheduled_time')
    
    markup = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📢 كل القنوات والمجموعات", callback_data=f"sch_target_{ad_id}_all")],
        [InlineKeyboardButton(text="📢 قنوات فقط", callback_data=f"sch_target_{ad_id}_channel")],
        [InlineKeyboardButton(text="👥 مجموعات فقط", callback_data=f"sch_target_{ad_id}_group")],
        [InlineKeyboardButton(text="⬅️ إلغاء", callback_data="panel_1")]
    ])
    
    msg = f"⏰ **تم تحديد الوقت:** {scheduled_time}\n\n🎯 اختر الهدف:"
    
    if is_callback:
        await obj.message.answer(msg, reply_markup=markup, parse_mode="Markdown")
    else:
        await obj.answer(msg, reply_markup=markup, parse_mode="Markdown")

async def schedule_target_selected(call: CallbackQuery, state: FSMContext):
    await call.answer()
    parts = call.data.split("_")
    ad_id = int(parts[2])
    target_type = parts[3]
    
    data = await state.get_data()
    scheduled_time = data.get('scheduled_time')
    
    broadcast_id = await db.schedule_broadcast(ad_id, scheduled_time, target_type)
    await db.update_ad_status(ad_id, 3)
    
    await smart_edit(
        call,
        f"✅ **تم جدولة البث بنجاح!**\n\n"
        f"🆔 الإعلان: #{ad_id}\n"
        f"⏰ الوقت: {scheduled_time}\n"
        f"🎯 الهدف: {target_type}\n"
        f"📊 رقم الجدولة: {broadcast_id}",
        kb.back_to_panel_kb(1),
        parse_mode="Markdown"
    )
    await state.clear()

# ================== البث الفوري ==================
async def broadcast_now(call: CallbackQuery):
    await call.answer("⏳ جاري البث...", show_alert=True)
    ad_id = int(call.data.split("_")[2])
    
    ad = await db.get_ad_by_id(ad_id)
    if not ad:
        await call.message.answer("❌ الإعلان غير موجود.")
        return
    
    ad_text = ad['text']
    chats = await db.get_approved_chats()
    if not chats:
        await call.message.answer("⚠️ لا توجد قنوات/مجموعات مقبولة للبث.")
        return
    
    status_msg = await call.message.answer(
        f"📢 **جاري البث الفوري**\n\n"
        f"📊 العدد: {len(chats)}\n"
        f"⏳ الحالة: جاري..."
    )
    
    sent = 0
    failed = 0
    
    for chat_id, title, chat_type in chats:
        try:
            await call.bot.send_message(chat_id, ad_text, parse_mode="HTML")
            await db.add_broadcast_log(ad_id, chat_id, chat_type, title, "sent")
            sent += 1
        except Exception:
            await db.add_broadcast_log(ad_id, chat_id, chat_type, title, "failed")
            failed += 1
        
        if (sent + failed) % 5 == 0:
            try:
                await status_msg.edit_text(
                    f"📢 **جاري البث**\n\n"
                    f"📊 الكلي: {len(chats)}\n"
                    f"✅ تم: {sent}\n"
                    f"❌ فشل: {failed}\n"
                    f"⏳ المتبقي: {len(chats) - sent - failed}"
                )
            except Exception:
                pass
    
    await db.update_ad_status(ad_id, 1)
    
    await status_msg.edit_text(
        f"✅ **اكتمل البث!**\n\n"
        f"📊 الكلي: {len(chats)}\n"
        f"✅ نجح: {sent}\n"
        f"❌ فشل: {failed}\n\n"
        f"🆔 الإعلان: #{ad_id}",
        reply_markup=kb.back_to_panel_kb(1),
        parse_mode="Markdown"
    )

async def show_stats(call: CallbackQuery):
    await call.answer()
    s = await db.get_bot_stats()
    text = (
        "📊 **إحصائيات البوت**\n\n"
        f"👥 المستخدمون: {s.get('users', 0)}\n"
        f"🏷️ المجموعات/القنوات: {s.get('groups', 0)}\n"
        f"📢 الإعلانات المنشورة: {s.get('ads', 0)}\n"
        f"💰 الأرباح: {s.get('earnings', 0)} ريال\n"
        f"🎁 الفعاليات: {s.get('giveaways', 0)}\n"
        f"⭐ إجمالي النقاط: {s.get('total_points', 0)}"
    )
    await smart_edit(call, text, kb.back_to_panel_kb(1), parse_mode="Markdown")

# ================================================================
# 🔹 اللوحة الثانية — الميزات التجارية
# ================================================================
async def vip_packages(call: CallbackQuery):
    await call.answer()
    packages = await db.get_vip_packages()
    lines = ["💼 **باقات الرعاية (VIP):**\n"]
    rows = []
    for pkg in packages:
        lines.append(f"• {pkg['name']}: {pkg['price']} ريال")
        rows.append([InlineKeyboardButton(text=f"✏️ {pkg['name']}", callback_data=f"edit_vip_{pkg['name']}")])
    rows.append([InlineKeyboardButton(text="⬅️ رجوع", callback_data="panel_2")])
    await smart_edit(call, "\n".join(lines), InlineKeyboardMarkup(inline_keyboard=rows), parse_mode="Markdown")

async def set_vip_price(call: CallbackQuery, state: FSMContext):
    await call.answer()
    pkg_name = call.data.split("_", 2)[2]
    await state.update_data(vip_pkg=pkg_name)
    await call.message.answer(f"💰 أدخل السعر الجديد لـ {pkg_name} (ريال):")
    await state.set_state(AdminStates.waiting_for_vip_price)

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

async def required_channels(call: CallbackQuery):
    await call.answer()
    channels = await db.get_required_channels()
    lines = ["🔗 **قنوات الاشتراك الإجباري:**\n"]
    rows = []
    if channels:
        for ch in channels:
            lines.append(f"• {ch['title']}")
            rows.append([InlineKeyboardButton(text=f"❌ حذف {ch['title']}", callback_data=f"del_ch_{ch['id']}")])
    else:
        lines.append("ℹ️ لا توجد قنوات.")
    rows.append([InlineKeyboardButton(text="➕ إضافة قناة", callback_data="add_channel")])
    rows.append([InlineKeyboardButton(text="⬅️ رجوع", callback_data="panel_2")])
    await smart_edit(call, "\n".join(lines), InlineKeyboardMarkup(inline_keyboard=rows), parse_mode="Markdown")

async def add_channel_start(call: CallbackQuery, state: FSMContext):
    await call.answer()
    await call.message.answer("🔗 أرسل رابط القناة أو @username:")
    await state.set_state(AdminStates.waiting_for_channel_link)

async def process_channel_link(message: Message, state: FSMContext):
    await db.add_required_channel(message.text)
    await message.answer("✅ تم إضافة القناة.", reply_markup=kb.back_to_panel_kb(2))
    await state.clear()

async def delete_channel(call: CallbackQuery):
    await call.answer()
    ch_id = int(call.data.split("_")[2])
    await db.remove_required_channel(ch_id)
    await call.message.answer("✅ تم حذف القناة.")

async def create_giveaway_start(call: CallbackQuery, state: FSMContext):
    await call.answer()
    await call.message.answer("🎁 أرسل اسم الفعالية:")
    await state.set_state(AdminStates.waiting_for_giveaway_title)

async def process_giveaway_title(message: Message, state: FSMContext):
    await state.update_data(title=message.text)
    await message.answer("🎯 أرسل وصف الجائزة:")
    await state.set_state(AdminStates.waiting_for_giveaway_prize)

async def process_giveaway_prize(message: Message, state: FSMContext):
    data = await state.get_data()
    await db.create_giveaway(data['title'], message.text)
    await message.answer("✅ تم إنشاء الفعالية بنجاح!", reply_markup=kb.back_to_panel_kb(2))
    await state.clear()

async def broadcast_start(call: CallbackQuery, state: FSMContext):
    await call.answer()
    await call.message.answer(
        "📢 **بث رسالة يدوية**\n\n"
        "أرسل الرسالة للبث (أو /cancel للإلغاء)\n\n"
        "⚠️ سيتم إرسالها لكل مستخدمي البوت",
        parse_mode="Markdown"
    )
    await state.set_state(AdminStates.waiting_for_broadcast)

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
# 🆕🆕🆕 إدارة الإعلانات التجارية (Commercial Ads Management)
# ================================================================
async def admin_commercial_ads(call: CallbackQuery):
    """عرض الإعلانات التجارية المعلقة"""
    await call.answer()
    ads = await db.get_pending_commercial_ads()
    if not ads:
        await smart_edit(
            call,
            "ℹ️ لا توجد إعلانات تجارية معلقة.",
            kb.back_to_panel_kb(2)
        )
        return
    
    text = f"📢 **إعلانات تجارية معلقة ({len(ads)})**\n\n"
    buttons = []
    for ad in ads:
        ad_id = ad[0]
        user_id = ad[1]
        content_text = ad[4] or ""
        price_stars = ad[9] or 0
        price_money = ad[10] or 0
        price = f"{price_stars} نجمة" if price_stars else f"{price_money} ريال"
        
        text += f"🆔 #{ad_id} | 👤 {user_id} | 💰 {price}\n"
        text += f"📝 {content_text[:50]}...\n\n"
        
        buttons.append([
            InlineKeyboardButton(text=f"✅ قبول #{ad_id}", callback_data=f"approve_commercial_{ad_id}"),
            InlineKeyboardButton(text=f"❌ رفض #{ad_id}", callback_data=f"reject_commercial_{ad_id}")
        ])
    
    buttons.append([InlineKeyboardButton(text="⬅️ رجوع", callback_data="panel_2")])
    
    await smart_edit(call, text, InlineKeyboardMarkup(inline_keyboard=buttons), parse_mode="Markdown")

async def approve_commercial_ad(call: CallbackQuery):
    """قبول إعلان تجاري"""
    await call.answer()
    ad_id = int(call.data.split("_")[2])
    await db.update_commercial_ad_status(ad_id, "active")
    
    # إشعار المستخدم
    ad = await db.get_commercial_ad(ad_id)
    if ad:
        await notify_commercial_active(call.bot, ad['user_id'], ad_id, 10)
    
    await call.message.answer(f"✅ تم قبول الإعلان التجاري #{ad_id} وبدأ البث")

async def reject_commercial_ad(call: CallbackQuery):
    """رفض إعلان تجاري"""
    await call.answer()
    ad_id = int(call.data.split("_")[2])
    await db.update_commercial_ad_status(ad_id, "rejected")
    await call.message.answer(f"❌ تم رفض الإعلان التجاري #{ad_id}")

# ================================================================
# 🆕🆕🆕 إدارة تبادل المتابعين (Exchange Ads Management)
# ================================================================
async def admin_exchange_ads(call: CallbackQuery):
    """عرض إعلانات التبادل المعلقة"""
    await call.answer()
    ads = await db.get_pending_exchange_ads()
    if not ads:
        await smart_edit(
            call,
            "ℹ️ لا توجد إعلانات تبادل معلقة.",
            kb.back_to_panel_kb(2)
        )
        return
    
    text = f"🔄 **إعلانات تبادل معلقة ({len(ads)})**\n\n"
    for ad in ads:
        ad_id = ad[0]
        user_id = ad[1]
        channel_id = ad[2]
        channel_size = ad[4]
        points = await db.calculate_exchange_points(channel_size)
        text += f"🆔 #{ad_id} | 👤 {user_id} | 📊 {channel_size} مشترك | ⭐ {points} نقطة\n"
    
    buttons = [
        [InlineKeyboardButton(text="✅ تحقق تلقائي من الكل", callback_data="verify_all_exchange")],
        [InlineKeyboardButton(text="⬅️ رجوع", callback_data="panel_2")]
    ]
    await smart_edit(call, text, InlineKeyboardMarkup(inline_keyboard=buttons), parse_mode="Markdown")

async def verify_all_exchange(call: CallbackQuery):
    """التحقق التلقائي من كل إعلانات التبادل"""
    await call.answer("⏳ جاري التحقق...", show_alert=True)
    ads = await db.get_pending_exchange_ads()
    verified = 0
    failed = 0
    
    for ad in ads:
        ad_id = ad[0]
        user_id = ad[1]
        channel_id = ad[2]
        channel_size = ad[4]
        
        try:
            member = await call.bot.get_chat_member(channel_id, call.bot.id)
            if member.status in ("administrator", "creator"):
                await db.update_exchange_ad_status(ad_id, "verified")
                points = await db.calculate_exchange_points(channel_size)
                await db.earn_points(user_id, points, f"تبادل متابعين - {channel_size} مشترك")
                await notify_exchange_verified(call.bot, user_id, points, channel_size)
                verified += 1
            else:
                failed += 1
        except:
            failed += 1
    
    await call.message.answer(
        f"✅ **اكتمل التحقق!**\n\n"
        f"✅ تم التحقق: {verified}\n"
        f"❌ فشل: {failed}",
        reply_markup=kb.back_to_panel_kb(2)
    )

# ================================================================
# 🆕🆕🆕 إدارة معلومات المطور (Developer Info Management)
# ================================================================
async def admin_developer_info(call: CallbackQuery):
    """عرض وإدارة معلومات المطور"""
    await call.answer()
    
    name = await db.get_developer_info("developer_name") or "غير محدد"
    username = await db.get_developer_info("developer_username") or "غير محدد"
    bio = await db.get_developer_info("developer_bio") or "غير محدد"
    service = await db.get_developer_info("bot_design_service") or "غير محدد"
    
    text = (
        f"👨‍💻 **معلومات المطور الحالية**\n\n"
        f"👤 **الاسم:** {name}\n"
        f"🔗 **اليوزر:** {username}\n"
        f"📝 **النبذة:** {bio}\n"
        f"🎨 **خدمة التصميم:** {service}\n\n"
        f"✏️ اختر ما تريد تعديله:"
    )
    
    markup = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✏️ تعديل الاسم", callback_data="edit_dev_name")],
        [InlineKeyboardButton(text="✏️ تعديل اليوزر", callback_data="edit_dev_username")],
        [InlineKeyboardButton(text="✏️ تعديل النبذة", callback_data="edit_dev_bio")],
        [InlineKeyboardButton(text="✏️ تعديل خدمة التصميم", callback_data="edit_dev_service")],
        [InlineKeyboardButton(text="⬅️ رجوع", callback_data="panel_3")]
    ])
    
    await smart_edit(call, text, markup, parse_mode="Markdown")

async def edit_dev_name(call: CallbackQuery, state: FSMContext):
    await call.answer()
    await call.message.answer("👤 أرسل الاسم الجديد:")
    await state.set_state(AdminStates.waiting_for_dev_name)

async def edit_dev_username(call: CallbackQuery, state: FSMContext):
    await call.answer()
    await call.message.answer("🔗 أرسل اليوزر الجديد (مثل: @username):")
    await state.set_state(AdminStates.waiting_for_dev_username)

async def edit_dev_bio(call: CallbackQuery, state: FSMContext):
    await call.answer()
    await call.message.answer("📝 أرسل النبذة الجديدة:")
    await state.set_state(AdminStates.waiting_for_dev_bio)

async def edit_dev_service(call: CallbackQuery, state: FSMContext):
    await call.answer()
    await call.message.answer("🎨 أرسل وصف خدمة التصميم الجديد:")
    await state.set_state(AdminStates.waiting_for_dev_service)

async def process_dev_name(message: Message, state: FSMContext):
    await db.set_developer_info("developer_name", message.text)
    await message.answer("✅ تم تحديث الاسم.", reply_markup=kb.back_to_panel_kb(3))
    await state.clear()

async def process_dev_username(message: Message, state: FSMContext):
    await db.set_developer_info("developer_username", message.text)
    await message.answer("✅ تم تحديث اليوزر.", reply_markup=kb.back_to_panel_kb(3))
    await state.clear()

async def process_dev_bio(message: Message, state: FSMContext):
    await db.set_developer_info("developer_bio", message.text)
    await message.answer("✅ تم تحديث النبذة.", reply_markup=kb.back_to_panel_kb(3))
    await state.clear()

async def process_dev_service(message: Message, state: FSMContext):
    await db.set_developer_info("bot_design_service", message.text)
    await message.answer("✅ تم تحديث خدمة التصميم.", reply_markup=kb.back_to_panel_kb(3))
    await state.clear()

# ================================================================
# 🆕🆕🆕 إدارة كوبونات الخصم (Coupon Management)
# ================================================================
async def admin_coupons(call: CallbackQuery):
    """عرض وإدارة الكوبونات"""
    await call.answer()
    
    c = await db.get_conn()
    cur = await c.execute("SELECT * FROM coupons WHERE is_active = 1")
    coupons = await cur.fetchall()
    
    if not coupons:
        text = "🎟️ **لا توجد كوبونات نشطة**\n\n"
    else:
        text = f"🎟️ **الكوبونات النشطة ({len(coupons)})**\n\n"
        for coupon in coupons:
            code = coupon[0]
            discount = coupon[1]
            max_uses = coupon[2]
            used = coupon[3]
            text += f"🏷️ **{code}**\n"
            text += f"   💰 خصم: {discount}%\n"
            text += f"   📊 الاستخدام: {used}/{max_uses if max_uses > 0 else '∞'}\n\n"
    
    buttons = [
        [InlineKeyboardButton(text="➕ إضافة كوبون", callback_data="add_coupon")],
        [InlineKeyboardButton(text="⬅️ رجوع", callback_data="panel_4")]
    ]
    
    await smart_edit(call, text, InlineKeyboardMarkup(inline_keyboard=buttons), parse_mode="Markdown")

async def add_coupon_start(call: CallbackQuery, state: FSMContext):
    await call.answer()
    await call.message.answer("🏷️ أرسل كود الكوبون (مثل: SUMMER20):")
    await state.set_state(AdminStates.waiting_for_coupon_code)

async def process_coupon_code(message: Message, state: FSMContext):
    code = message.text.strip().upper()
    await state.update_data(coupon_code=code)
    await message.answer("💰 أرسل نسبة الخصم (مثل: 20 لـ 20%):")
    await state.set_state(AdminStates.waiting_for_coupon_discount)

async def process_coupon_discount(message: Message, state: FSMContext):
    try:
        discount = int(message.text)
        if discount < 1 or discount > 100:
            await message.answer("❌ النسبة يجب أن تكون بين 1 و 100")
            return
    except ValueError:
        await message.answer("❌ أدخل رقماً صحيحاً")
        return
    
    data = await state.get_data()
    code = data['coupon_code']
    
    await db.add_coupon(code, discount, max_uses=100)
    await message.answer(
        f"✅ **تم إنشاء الكوبون!**\n\n"
        f"🏷️ الكود: {code}\n"
        f"💰 الخصم: {discount}%\n"
        f"📊 الحد الأقصى: 100 استخدام",
        reply_markup=kb.back_to_panel_kb(4)
    )
    await state.clear()

# ================================================================
# 🔹 اللوحة الثالثة — التحكم بالميزات
# ================================================================
async def spam_settings(call: CallbackQuery):
    await call.answer()
    on = await db.get_setting("spam_protection", 1)
    text = (
        "🛡️ **إعدادات الحماية**\n\n"
        f"🚫 منع السبام: {'✅ مفعّل' if on else '❌ معطّل'}\n"
        "⏱️ الحد: 5 رسائل / 10 ثوانٍ\n"
        "🔒 حماية الطرد: ✅"
    )
    markup = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔄 تبديل السبام", callback_data="spam_toggle")],
        [InlineKeyboardButton(text="⬅️ رجوع", callback_data="panel_3")]
    ])
    await smart_edit(call, text, markup, parse_mode="Markdown")

async def spam_toggle(call: CallbackQuery):
    await call.answer()
    current = await db.get_setting("spam_protection", 1)
    new_val = 0 if current else 1
    await db.set_setting("spam_protection", new_val)
    await smart_edit(
        call,
        f"🛡️ منع السبام: {'✅ مفعّل' if new_val else '❌ معطّل'}",
        kb.back_to_panel_kb(3)
    )

async def auto_messages(call: CallbackQuery):
    await call.answer()
    msgs = await db.get_auto_messages()
    lines = ["📝 **الرسائل التلقائية:**\n"]
    rows = []
    for key, value in msgs.items():
        lines.append(f"• {key}: {value[:35]}...")
        rows.append([InlineKeyboardButton(text=f"✏️ {key}", callback_data=f"edit_msg_{key}")])
    rows.append([InlineKeyboardButton(text="⬅️ رجوع", callback_data="panel_3")])
    await smart_edit(call, "\n".join(lines), InlineKeyboardMarkup(inline_keyboard=rows), parse_mode="Markdown")

async def edit_auto_msg(call: CallbackQuery, state: FSMContext):
    await call.answer()
    key = call.data.split("_", 2)[2]
    await state.update_data(msg_key=key)
    await call.message.answer(f"✏️ أدخل النص الجديد لـ {key}:")
    await state.set_state(AdminStates.waiting_for_auto_msg)

async def process_auto_msg(message: Message, state: FSMContext):
    data = await state.get_data()
    await db.set_auto_message(data['msg_key'], message.text)
    await message.answer("✅ تم التحديث.", reply_markup=kb.back_to_panel_kb(3))
    await state.clear()

async def points_settings(call: CallbackQuery):
    await call.answer()
    rate = await db.get_setting("points_rate", 10)
    comm = await db.get_setting("commission", 10)
    daily_limit = await db.get_setting("daily_points_limit", 50)
    text = (
        "⭐ **إعدادات النقاط والعمولات**\n\n"
        f"🎯 النقاط/إعلان: {rate}\n"
        f"💰 عمولة البوت: {comm}%\n"
        f"📊 الحد اليومي: {daily_limit} نقطة\n"
        f"🎁 حد السحب: 100 نقطة"
    )
    markup = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✏️ النقاط/إعلان", callback_data="edit_points_rate")],
        [InlineKeyboardButton(text="✏️ العمولة", callback_data="edit_commission")],
        [InlineKeyboardButton(text="✏️ الحد اليومي", callback_data="edit_daily_limit")],
        [InlineKeyboardButton(text="⬅️ رجوع", callback_data="panel_3")]
    ])
    await smart_edit(call, text, markup, parse_mode="Markdown")

async def edit_points_rate(call: CallbackQuery, state: FSMContext):
    await call.answer()
    await state.update_data(setting="points_rate")
    await call.message.answer("🎯 أدخل قيمة النقاط الجديدة:")
    await state.set_state(AdminStates.waiting_for_points_rate)

async def edit_commission(call: CallbackQuery, state: FSMContext):
    await call.answer()
    await state.update_data(setting="commission")
    await call.message.answer("💰 أدخل نسبة العمولة (%):")
    await state.set_state(AdminStates.waiting_for_points_rate)

async def edit_daily_limit(call: CallbackQuery, state: FSMContext):
    await call.answer()
    await state.update_data(setting="daily_points_limit")
    await call.message.answer("📊 أدخل الحد اليومي للنقاط:")
    await state.set_state(AdminStates.waiting_for_points_rate)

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

# ================================================================
# 🔹 اللوحة الرابعة — نظام النقاط والدفع
# ================================================================
async def points_stats(call: CallbackQuery):
    await call.answer()
    s = await db.get_bot_stats()
    text = (
        "💰 **إحصائيات نظام النقاط**\n\n"
        f"⭐ إجمالي النقاط في النظام: {s.get('total_points', 0)}\n"
        f"👥 المستخدمون: {s.get('users', 0)}\n"
        f"📊 متوسط النقاط/مستخدم: {s.get('total_points', 0) // max(s.get('users', 1), 1)}"
    )
    await smart_edit(call, text, kb.back_to_panel_kb(4), parse_mode="Markdown")

async def top_users(call: CallbackQuery):
    await call.answer()
    top = await db.get_top_users(10)
    
    if not top:
        await smart_edit(call, "ℹ️ لا يوجد مستخدمون بعد.", kb.back_to_panel_kb(4))
        return
    
    text = "🏆 **أفضل 10 مستخدمين:**\n\n"
    medals = ['🥇', '🥈', '🥉']
    
    for i, user in enumerate(top):
        user_id = user[0]
        username = user[1] or "مستخدم"
        points = user[2]
        badge = user[3]
        level = user[4]
        
        medal = medals[i] if i < 3 else f"{i+1}."
        badge_info = await db.get_badge_info(badge)
        
        text += f"{medal} **{username}**\n"
        text += f"   ⭐ {points} نقطة | {badge_info['emoji']} {badge_info['name']} | Lv.{level}\n\n"
    
    await smart_edit(call, text, kb.back_to_panel_kb(4), parse_mode="Markdown")

async def referral_stats(call: CallbackQuery):
    await call.answer()
    text = (
        "👥 **نظام الإحالة**\n\n"
        "📊 كل مستخدم له كود إحالة فريد\n"
        "🎁 20 نقطة للداعي + 10 نقاط للمدعو\n\n"
        "📈 الإحالات تزيد من تفاعل البوت\n"
        "وتجلب مستخدمين جدد مجاناً!"
    )
    await smart_edit(call, text, kb.back_to_panel_kb(4), parse_mode="Markdown")

async def payment_settings_panel(call: CallbackQuery):
    await call.answer()
    
    payment_enabled = await db.get_payment_setting("payment_enabled", "0")
    stars_enabled = await db.get_payment_setting("stars_enabled", "0")
    bank_enabled = await db.get_payment_setting("bank_transfer_enabled", "0")
    
    text = (
        "💳 **إعدادات الدفع**\n\n"
        f"🟢 الدفع العام: {'✅ مفعّل' if payment_enabled == '1' else '❌ معطّل'}\n"
        f"⭐ Telegram Stars: {'✅ مفعّل' if stars_enabled == '1' else '❌ معطّل'}\n"
        f"🏦 تحويل بنكي: {'✅ مفعّل' if bank_enabled == '1' else '❌ معطّل'}\n\n"
        "⚠️ فعّل الدفع فقط عندما تكون جاهزاً!"
    )
    
    markup = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(
            text=f"{'❌ تعطيل' if payment_enabled == '1' else '✅ تفعيل'} الدفع العام",
            callback_data="toggle_payment"
        )],
        [InlineKeyboardButton(
            text=f"{'❌ تعطيل' if stars_enabled == '1' else '✅ تفعيل'} Stars",
            callback_data="toggle_stars"
        )],
        [InlineKeyboardButton(
            text=f"{'❌ تعطيل' if bank_enabled == '1' else '✅ تفعيل'} تحويل بنكي",
            callback_data="toggle_bank"
        )],
        [InlineKeyboardButton(text="⬅️ رجوع", callback_data="panel_4")]
    ])
    
    await smart_edit(call, text, markup, parse_mode="Markdown")

async def toggle_payment(call: CallbackQuery):
    await call.answer()
    current = await db.get_payment_setting("payment_enabled", "0")
    new_val = "0" if current == "1" else "1"
    await db.set_payment_setting("payment_enabled", new_val)
    await smart_edit(
        call,
        f"💳 الدفع العام: {'✅ مفعّل' if new_val == '1' else '❌ معطّل'}",
        kb.back_to_panel_kb(4)
    )

async def toggle_stars(call: CallbackQuery):
    await call.answer()
    current = await db.get_payment_setting("stars_enabled", "0")
    new_val = "0" if current == "1" else "1"
    await db.set_payment_setting("stars_enabled", new_val)
    await smart_edit(
        call,
        f"⭐ Stars: {'✅ مفعّل' if new_val == '1' else '❌ معطّل'}",
        kb.back_to_panel_kb(4)
    )

async def toggle_bank(call: CallbackQuery):
    await call.answer()
    current = await db.get_payment_setting("bank_transfer_enabled", "0")
    new_val = "0" if current == "1" else "1"
    await db.set_payment_setting("bank_transfer_enabled", new_val)
    await smart_edit(
        call,
        f"🏦 تحويل بنكي: {'✅ مفعّل' if new_val == '1' else '❌ معطّل'}",
        kb.back_to_panel_kb(4)
    )

async def pending_payment_orders(call: CallbackQuery):
    await call.answer()
    orders = await db.get_pending_payment_orders()
    
    if not orders:
        await smart_edit(
            call,
            "ℹ️ لا توجد طلبات دفع معلقة.",
            kb.back_to_panel_kb(4)
        )
        return
    
    await smart_edit(
        call,
        f"💰 **طلبات الدفع المعلقة ({len(orders)})**\n\n⬇️ التفاصيل أدناه:",
        kb.back_to_panel_kb(4),
        parse_mode="Markdown"
    )
    
    for order in orders:
        order_id = order[0]
        user_id = order[1]
        amount = order[2]
        method = order[3]
        proof = order[4]
        username = order[6]
        
        text = (
            f"💰 **طلب دفع #{order_id}**\n\n"
            f"👤 المستخدم: {username or user_id}\n"
            f"💵 المبلغ: {amount} ريال\n"
            f"🏦 الطريقة: {method}\n"
            f"📎 الإثبات: {proof or 'لا يوجد'}"
        )
        
        markup = InlineKeyboardMarkup(inline_keyboard=[
            [
                InlineKeyboardButton(text="✅ قبول", callback_data=f"approve_pay_{order_id}"),
                InlineKeyboardButton(text="❌ رفض", callback_data=f"reject_pay_{order_id}")
            ]
        ])
        
        await call.message.answer(text, reply_markup=markup, parse_mode="Markdown")

async def approve_payment(call: CallbackQuery):
    await call.answer()
    order_id = int(call.data.split("_")[2])
    await db.update_payment_order(order_id, "approved")
    
    c = await db.get_conn()
    cur = await c.execute("SELECT user_id, amount FROM payment_orders WHERE id = ?", (order_id,))
    order = await cur.fetchone()
    
    if order:
        user_id, amount = order
        await db.add_balance(user_id, amount)
        await db.add_payment(user_id, amount, "manual_transfer")
        await notify_user(call.bot, user_id, "✅ تم قبول طلب الدفع",
                         f"💰 تم إضافة {amount} ريال إلى رصيدك")
        await call.message.answer(f"✅ تم قبول الطلب #{order_id} وإشعار المستخدم")
    else:
        await call.message.answer(f"✅ تم قبول الطلب #{order_id}.")

async def reject_payment(call: CallbackQuery):
    await call.answer()
    order_id = int(call.data.split("_")[2])
    await db.update_payment_order(order_id, "rejected")
    await call.message.answer(f"❌ تم رفض الطلب #{order_id}.")

async def edit_points_config(call: CallbackQuery, state: FSMContext):
    await call.answer()
    config_type = call.data.split("_")[2]
    await state.update_data(config_type=config_type)
    
    labels = {
        'referral': 'نقاط الدعوة',
        'join': 'نقاط الانضمام',
        'daily': 'نقاط الدخول اليومي',
        'ad': 'نقاط الإعلان',
        'subscribe': 'نقاط الاشتراك'
    }
    
    await call.message.answer(f"✏️ أدخل قيمة {labels.get(config_type, config_type)}:")
    await state.set_state(AdminStates.waiting_for_points_rate)

async def process_points_config(message: Message, state: FSMContext):
    data = await state.get_data()
    config_type = data.get('config_type')
    
    try:
        value = int(message.text)
    except ValueError:
        await message.answer("❌ رقم صحيح فقط.")
        return
    
    config_keys = {
        'referral': 'points_per_referral',
        'join': 'points_per_join',
        'daily': 'points_per_daily',
        'ad': 'points_per_ad',
        'subscribe': 'points_per_subscribe'
    }
    
    key = config_keys.get(config_type)
    if key:
        await db.set_setting(key, value)
        await message.answer(f"✅ تم تحديث {config_type} إلى {value}.")
    
    await state.clear()
