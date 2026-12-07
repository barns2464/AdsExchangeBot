from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder

def main_menu_keyboard():
    kb = InlineKeyboardBuilder()
    kb.button(text="📢 إضافة إعلان", callback_data="add_new_ad")
    kb.button(text="🎁 المشاركة في السحب", callback_data="join_giveaway")
    kb.button(text="📊 رصيدي", callback_data="my_balance")
    kb.adjust(1)
    return kb.as_markup()

def admin_panel_keyboard():
    kb = InlineKeyboardBuilder()
    kb.button(text="📊 الإحصائيات", callback_data="admin_stats")
    kb.button(text="✅ طلبات المجموعات", callback_data="admin_pending_groups")
    kb.button(text="🎁 إنشاء فعالية/جائزة", callback_data="admin_create_giveaway")
    kb.button(text="📢 بث رسالة", callback_data="admin_broadcast")
    kb.button(text="🔙 إغلاق", callback_data="close_admin")
    kb.adjust(1)
    return kb.as_markup()