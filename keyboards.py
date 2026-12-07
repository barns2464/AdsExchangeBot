from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

# ================================================================
# 🎨 لوحة المستخدم الرئيسية (محدّثة)
# ================================================================
def main_user_keyboard():
    """لوحة المستخدم الرئيسية - تصميم جذاب"""
    kb = [
        [
            InlineKeyboardButton(text="📢 إضافة إعلان", callback_data="add_ad"),
            InlineKeyboardButton(text="🏢 إضافة مجموعة", callback_data="add_group")
        ],
        [
            InlineKeyboardButton(text="🎁 السحوبات", callback_data="show_giveaways"),
            InlineKeyboardButton(text="💳 رصيدي", callback_data="show_balance")
        ],
        [
            InlineKeyboardButton(text="👥 دعوة صديق", callback_data="invite_friends"),
            InlineKeyboardButton(text="📋 مهام اليوم", callback_data="daily_quests")
        ],
        [
            InlineKeyboardButton(text="🏅 أوسمتي", callback_data="my_badge")
        ]
    ]
    return InlineKeyboardMarkup(inline_keyboard=kb)

# ================================================================
# 👑 لوحة التحكم الرئيسية (4 لوحات)
# ================================================================
def main_panel_kb():
    """لوحة التحكم الرئيسية - 4 لوحات"""
    kb = [
        [InlineKeyboardButton(text="🔹 اللوحة الأولى — الأساسية", callback_data="panel_1")],
        [InlineKeyboardButton(text="🔹 اللوحة الثانية — التجارية", callback_data="panel_2")],
        [InlineKeyboardButton(text="🔹 اللوحة الثالثة — التحكم", callback_data="panel_3")],
        [InlineKeyboardButton(text="🔹 اللوحة الرابعة — النقاط والدفع", callback_data="panel_4")],
    ]
    return InlineKeyboardMarkup(inline_keyboard=kb)

# ================================================================
# 🔹 اللوحة الأولى — الإدارة الأساسية
# ================================================================
def panel_1_kb():
    """اللوحة الأولى - إدارة المجموعات والإعلانات"""
    kb = [
        [
            InlineKeyboardButton(text="✅ طلبات المجموعات", callback_data="admin_pending_groups"),
            InlineKeyboardButton(text="📝 طلبات الإعلانات", callback_data="admin_pending_ads")
        ],
        [
            InlineKeyboardButton(text="📊 إحصائيات البوت", callback_data="admin_stats")
        ],
        [
            InlineKeyboardButton(text="🏠 الرئيسية", callback_data="main_panel"),
            InlineKeyboardButton(text="➡️ التالية", callback_data="panel_2")
        ],
    ]
    return InlineKeyboardMarkup(inline_keyboard=kb)

# ================================================================
# 🔹 اللوحة الثانية — الميزات التجارية
# ================================================================
def panel_2_kb():
    """اللوحة الثانية - VIP وقنوات وفعاليات وبث"""
    kb = [
        [
            InlineKeyboardButton(text="💼 باقات VIP", callback_data="admin_vip_packages"),
            InlineKeyboardButton(text="🔗 قنوات الاشتراك", callback_data="admin_required_channels")
        ],
        [
            InlineKeyboardButton(text="🎁 إنشاء فعالية", callback_data="admin_create_giveaway"),
            InlineKeyboardButton(text="📢 بث رسالة", callback_data="admin_broadcast")
        ],
        [
            InlineKeyboardButton(text="⬅️ السابقة", callback_data="panel_1"),
            InlineKeyboardButton(text="🏠 الرئيسية", callback_data="main_panel"),
            InlineKeyboardButton(text="➡️ التالية", callback_data="panel_3")
        ],
    ]
    return InlineKeyboardMarkup(inline_keyboard=kb)

# ================================================================
# 🔹 اللوحة الثالثة — التحكم بالميزات
# ================================================================
def panel_3_kb():
    """اللوحة الثالثة - حماية ورسائل ونقاط"""
    kb = [
        [
            InlineKeyboardButton(text="🛡️ إعدادات الحماية", callback_data="admin_spam_settings"),
            InlineKeyboardButton(text="📝 الرسائل التلقائية", callback_data="admin_auto_messages")
        ],
        [
            InlineKeyboardButton(text="⭐ النقاط والعمولات", callback_data="admin_points_settings")
        ],
        [
            InlineKeyboardButton(text="⬅️ السابقة", callback_data="panel_2"),
            InlineKeyboardButton(text="🏠 الرئيسية", callback_data="main_panel"),
            InlineKeyboardButton(text="➡️ التالية", callback_data="panel_4")
        ],
    ]
    return InlineKeyboardMarkup(inline_keyboard=kb)

# ================================================================
# 🔹 اللوحة الرابعة — نظام النقاط والدفع (جديدة!)
# ================================================================
def panel_4_kb():
    """اللوحة الرابعة - نقاط وإحالة ودفع"""
    kb = [
        [
            InlineKeyboardButton(text="📊 إحصائيات النقاط", callback_data="points_stats"),
            InlineKeyboardButton(text="🏆 المتصدرين", callback_data="top_users")
        ],
        [
            InlineKeyboardButton(text="👥 نظام الإحالة", callback_data="referral_stats"),
            InlineKeyboardButton(text="💳 إعدادات الدفع", callback_data="payment_settings")
        ],
        [
            InlineKeyboardButton(text="📝 طلبات الدفع", callback_data="pending_payments")
        ],
        [
            InlineKeyboardButton(text="⬅️ السابقة", callback_data="panel_3"),
            InlineKeyboardButton(text="🏠 الرئيسية", callback_data="main_panel")
        ],
    ]
    return InlineKeyboardMarkup(inline_keyboard=kb)

# ================================================================
# 🔙 زر الرجوع العام
# ================================================================
def back_to_panel_kb(panel_id):
    """زر رجوع للوحة محددة"""
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="⬅️ رجوع", callback_data=f"panel_{panel_id}")]
    ])

# ================================================================
# 🎯 لوحة لوحة الأدمن البسيطة
# ================================================================
def admin_panel_keyboard():
    """لوحة الأدمن البسيطة (نفس الرئيسية)"""
    return main_panel_kb()

# ================================================================
# 🎁 لوحة الفعاليات (للمستخدم)
# ================================================================
def giveaway_keyboard(giveaway_id):
    """زر المشاركة في سحب معين"""
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🎯 مشاركة (50 نقطة)", callback_data=f"join_giveaway_{giveaway_id}")]
    ])

# ================================================================
# 👥 لوحة دعوة الأصدقاء
# ================================================================
def invite_friends_keyboard(ref_link):
    """أزرار دعوة الأصدقاء"""
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📤 مشاركة الرابط", switch_inline_query=ref_link)],
        [InlineKeyboardButton(text="⬅️ رجوع", callback_data="main_menu")]
    ])

# ================================================================
# 📋 لوحة المهام اليومية
# ================================================================
def daily_quests_keyboard(quests):
    """أزرار المهام اليومية"""
    quest_names = {
        'daily_login': '🌅 الدخول اليومي',
        'send_ad': '📢 إرسال إعلان',
        'invite_friend': '👥 دعوة صديق',
        'subscribe_channel': '📢 الاشتراك في قناة'
    }
    
    kb = []
    for quest_key, quest_name in quest_names.items():
        if not quests.get(quest_key, 0):
            kb.append([InlineKeyboardButton(
                text=f"✅ إكمال {quest_name}",
                callback_data=f"complete_quest_{quest_key}"
            )])
    
    kb.append([InlineKeyboardButton(text="⬅️ رجوع", callback_data="main_menu")])
    return InlineKeyboardMarkup(inline_keyboard=kb)

# ================================================================
# 💳 لوحة الدفع (عند التفعيل)
# ================================================================
def payment_keyboard():
    """أزرار الدفع عند التفعيل"""
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="⭐ شراء بالنجوم", callback_data="pay_stars")],
        [InlineKeyboardButton(text="🏦 تحويل بنكي", callback_data="pay_bank")],
        [InlineKeyboardButton(text="⬅️ رجوع", callback_data="main_menu")]
    ])

# ================================================================
# 📊 لوحة إحصائيات البث
# ================================================================
def broadcast_stats_keyboard(ad_id):
    """أزرار إحصائيات البث"""
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📊 تفاصيل البث", callback_data=f"broadcast_stats_{ad_id}")],
        [InlineKeyboardButton(text="⬅️ رجوع", callback_data="panel_1")]
    ])

# ================================================================
# 🎨 لوحة اختيار باقة البث
# ================================================================
def broadcast_package_keyboard(ad_id):
    """اختيار باقة البث بالنقاط"""
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📢 10 قنوات (100 نقطة)", callback_data=f"pkg_10_{ad_id}")],
        [InlineKeyboardButton(text="📢 50 قناة (400 نقطة)", callback_data=f"pkg_50_{ad_id}")],
        [InlineKeyboardButton(text="📢 كل القنوات (1000 نقطة)", callback_data=f"pkg_all_{ad_id}")],
        [InlineKeyboardButton(text="⬅️ إلغاء", callback_data="panel_1")]
    ])
