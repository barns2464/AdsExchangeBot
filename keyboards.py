from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

# ================================================================
# 🎨 لوحة المستخدم الرئيسية
# ================================================================
def main_user_keyboard():
    kb = [
        [
            InlineKeyboardButton(text="📢 إعلان تجاري", callback_data="commercial_ad"),
            InlineKeyboardButton(text="🔄 تبادل متابعين", callback_data="exchange_ad")
        ],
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
            InlineKeyboardButton(text="🏅 أوسمتي", callback_data="my_badge"),
            InlineKeyboardButton(text="👨‍💻 المطور", callback_data="developer_info")
        ]
    ]
    return InlineKeyboardMarkup(inline_keyboard=kb)

# ================================================================
# 👑 لوحة التحكم الرئيسية (4 لوحات)
# ================================================================
def main_panel_kb():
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
    kb = [
        [
            InlineKeyboardButton(text="💼 باقات VIP", callback_data="admin_vip_packages"),
            InlineKeyboardButton(text="🔗 قنوات الاشتراك", callback_data="admin_required_channels")
        ],
        [
            InlineKeyboardButton(text="📢 إدارة الإعلانات التجارية", callback_data="admin_commercial_ads"),
            InlineKeyboardButton(text="🔄 إدارة التبادل", callback_data="admin_exchange_ads")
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
    kb = [
        [
            InlineKeyboardButton(text="🛡️ إعدادات الحماية", callback_data="admin_spam_settings"),
            InlineKeyboardButton(text="📝 الرسائل التلقائية", callback_data="admin_auto_messages")
        ],
        [
            InlineKeyboardButton(text="⭐ النقاط والعمولات", callback_data="admin_points_settings"),
            InlineKeyboardButton(text="👨‍💻 معلومات المطور", callback_data="admin_developer_info")
        ],
        [
            InlineKeyboardButton(text="⬅️ السابقة", callback_data="panel_2"),
            InlineKeyboardButton(text="🏠 الرئيسية", callback_data="main_panel"),
            InlineKeyboardButton(text="➡️ التالية", callback_data="panel_4")
        ],
    ]
    return InlineKeyboardMarkup(inline_keyboard=kb)

# ================================================================
# 🔹 اللوحة الرابعة — النقاط والدفع
# ================================================================
def panel_4_kb():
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
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="⬅️ رجوع", callback_data=f"panel_{panel_id}")]
    ])

def admin_panel_keyboard():
    return main_panel_kb()

# ================================================================
# 📢 باقات الإعلانات التجارية
# ================================================================
def commercial_ad_packages_kb():
    kb = [
        [InlineKeyboardButton(text="🥉 برونزية - 50 نجمة", callback_data="pkg_bronze")],
        [InlineKeyboardButton(text="🥈 فضية - 150 نجمة", callback_data="pkg_silver")],
        [InlineKeyboardButton(text="🥇 ذهبية - 350 نجمة", callback_data="pkg_gold")],
        [InlineKeyboardButton(text="💎 ماسية - 800 نجمة", callback_data="pkg_diamond")],
        [InlineKeyboardButton(text="⬅️ رجوع", callback_data="main_menu")]
    ]
    return InlineKeyboardMarkup(inline_keyboard=kb)

# ================================================================
# 🔄 تبادل المتابعين
# ================================================================
def exchange_ad_options_kb():
    kb = [
        [InlineKeyboardButton(text="📝 إرسال إعلان للتبادل", callback_data="exchange_send")],
        [InlineKeyboardButton(text="📊 إحصائيات التبادل", callback_data="exchange_stats")],
        [InlineKeyboardButton(text="⬅️ رجوع", callback_data="main_menu")]
    ]
    return InlineKeyboardMarkup(inline_keyboard=kb)

# ================================================================
# 👨‍💻 معلومات المطور
# ================================================================
def developer_info_kb():
    kb = [
        [InlineKeyboardButton(text="👤 معلومات المطور", callback_data="dev_info_show")],
        [InlineKeyboardButton(text="📩 تواصل مع المطور", callback_data="dev_contact")],
        [InlineKeyboardButton(text="🎨 تصميم بوت تليجرام", callback_data="dev_bot_design")],
        [InlineKeyboardButton(text="⬅️ رجوع", callback_data="main_menu")]
    ]
    return InlineKeyboardMarkup(inline_keyboard=kb)

# ================================================================
# 🎁 لوحة الفعاليات
# ================================================================
def giveaway_keyboard(giveaway_id):
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🎯 مشاركة (50 نقطة)", callback_data=f"join_giveaway_{giveaway_id}")]
    ])

# ================================================================
# 👥 دعوة الأصدقاء
# ================================================================
def invite_friends_keyboard(ref_link):
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📤 مشاركة الرابط", switch_inline_query=ref_link)],
        [InlineKeyboardButton(text="⬅️ رجوع", callback_data="main_menu")]
    ])

# ================================================================
# 📋 المهام اليومية
# ================================================================
def daily_quests_keyboard(quests):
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
# 💳 الدفع
# ================================================================
def payment_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="⭐ شراء بالنجوم", callback_data="pay_stars")],
        [InlineKeyboardButton(text="🏦 تحويل بنكي", callback_data="pay_bank")],
        [InlineKeyboardButton(text="⬅️ رجوع", callback_data="main_menu")]
    ])

# ================================================================
# 📊 إحصائيات البث
# ================================================================
def broadcast_stats_keyboard(ad_id):
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📊 تفاصيل البث", callback_data=f"broadcast_stats_{ad_id}")],
        [InlineKeyboardButton(text="⬅️ رجوع", callback_data="panel_1")]
    ])

# ================================================================
# 🎨 باقات البث بالنقاط
# ================================================================
def broadcast_package_keyboard(ad_id):
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📢 10 قنوات (100 نقطة)", callback_data=f"pkg_10_{ad_id}")],
        [InlineKeyboardButton(text="📢 50 قناة (400 نقطة)", callback_data=f"pkg_50_{ad_id}")],
        [InlineKeyboardButton(text="📢 كل القنوات (1000 نقطة)", callback_data=f"pkg_all_{ad_id}")],
        [InlineKeyboardButton(text="⬅️ إلغاء", callback_data="panel_1")]
    ])

# ================================================================
# 📢 خيارات نوع الجمهور (إعلانات تجارية)
# ================================================================
def audience_selection_kb():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="💻 تقني", callback_data="audience_tech")],
        [InlineKeyboardButton(text="🎮 ترفيهي", callback_data="audience_entertainment")],
        [InlineKeyboardButton(text="📚 تعليمي", callback_data="audience_education")],
        [InlineKeyboardButton(text="🌐 عام", callback_data="audience_general")],
        [InlineKeyboardButton(text="⬅️ إلغاء", callback_data="main_menu")]
    ])

# ================================================================
# 💳 طرق الدفع
# ================================================================
def payment_method_kb():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="⭐ نجوم تليجرام", callback_data="pay_stars_commercial")],
        [InlineKeyboardButton(text="🏦 تحويل بنكي", callback_data="pay_bank_commercial")],
        [InlineKeyboardButton(text="❌ إلغاء", callback_data="main_menu")]
    ])

# ================================================================
# 👨‍💻 إدارة المطور (للأدمن)
# ================================================================
def admin_developer_info_kb():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✏️ تعديل الاسم", callback_data="edit_dev_name")],
        [InlineKeyboardButton(text="✏️ تعديل اليوزر", callback_data="edit_dev_username")],
        [InlineKeyboardButton(text="✏️ تعديل النبذة", callback_data="edit_dev_bio")],
        [InlineKeyboardButton(text="✏️ تعديل خدمة التصميم", callback_data="edit_dev_service")],
        [InlineKeyboardButton(text="⬅️ رجوع", callback_data="panel_3")]
    ])
