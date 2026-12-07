from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

# ============ لوحة المستخدم الرئيسية ============
def main_user_keyboard():
    kb = [
        [InlineKeyboardButton(text="📢 إضافة إعلان", callback_data="add_ad")],
        [InlineKeyboardButton(text="🎁 المشاركة في السحب", callback_data="show_giveaways")],
        [InlineKeyboardButton(text="💳 رصيدي", callback_data="show_balance")],
    ]
    return InlineKeyboardMarkup(inline_keyboard=kb)

# ============ لوحة الإدارة الرئيسية ============
def main_panel_kb():
    kb = [
        [InlineKeyboardButton(text="🔹 اللوحة الأولى — الأساسية", callback_data="panel_1")],
        [InlineKeyboardButton(text="🔹 اللوحة الثانية — التجارية", callback_data="panel_2")],
        [InlineKeyboardButton(text="🔹 اللوحة الثالثة — التحكم", callback_data="panel_3")],
    ]
    return InlineKeyboardMarkup(inline_keyboard=kb)

# ============ اللوحة الأولى ============
def panel_1_kb():
    kb = [
        [InlineKeyboardButton(text="✅ طلبات المجموعات", callback_data="admin_pending_groups")],
        [InlineKeyboardButton(text="📝 طلبات الإعلانات", callback_data="admin_pending_ads")],
        [InlineKeyboardButton(text="📊 إحصائيات البوت", callback_data="admin_stats")],
        [InlineKeyboardButton(text="🏠 الرئيسية", callback_data="main_panel"),
         InlineKeyboardButton(text="➡️ التالية", callback_data="panel_2")],
    ]
    return InlineKeyboardMarkup(inline_keyboard=kb)

# ============ اللوحة الثانية ============
def panel_2_kb():
    kb = [
        [InlineKeyboardButton(text="💼 باقات VIP", callback_data="admin_vip_packages")],
        [InlineKeyboardButton(text="🔗 قنوات الاشتراك", callback_data="admin_required_channels")],
        [InlineKeyboardButton(text="🎁 إنشاء فعالية", callback_data="admin_create_giveaway")],
        [InlineKeyboardButton(text="📢 بث رسالة", callback_data="admin_broadcast")],
        [InlineKeyboardButton(text="⬅️ السابقة", callback_data="panel_1"),
         InlineKeyboardButton(text="🏠 الرئيسية", callback_data="main_panel"),
         InlineKeyboardButton(text="➡️ التالية", callback_data="panel_3")],
    ]
    return InlineKeyboardMarkup(inline_keyboard=kb)

# ============ اللوحة الثالثة ============
def panel_3_kb():
    kb = [
        [InlineKeyboardButton(text="🛡️ إعدادات الحماية", callback_data="admin_spam_settings")],
        [InlineKeyboardButton(text="📝 الرسائل التلقائية", callback_data="admin_auto_messages")],
        [InlineKeyboardButton(text="⭐ النقاط والعمولات", callback_data="admin_points_settings")],
        [InlineKeyboardButton(text="⬅️ السابقة", callback_data="panel_2"),
         InlineKeyboardButton(text="🏠 الرئيسية", callback_data="main_panel")],
    ]
    return InlineKeyboardMarkup(inline_keyboard=kb)

# ============ زر رجوع ============
def back_to_panel_kb(panel_id):
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="⬅️ رجوع", callback_data=f"panel_{panel_id}")]
    ])

# ============ لوحة الأدمن البسيطة (للدخول السريع) ============
def admin_panel_keyboard():
    return main_panel_kb()
