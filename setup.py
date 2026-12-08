"""
🦅 بوت النسر - سكريبت الإعداد التلقائي
يُنشئ كل الملفات والمجلدات تلقائياً
"""

import os

def create_file(path, content):
    """إنشاء ملف مع محتواه"""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)
    print(f"✅ تم إنشاء: {path}")

# ================================================================
# 1️⃣ main.py
# ================================================================
main_py = '''"""
🦅 بوت النسر - AdsExchangeBot
نظام Plugins ديناميكي
"""

import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from apscheduler.schedulers.asyncio import AsyncIOScheduler

from config import BOT_TOKEN
import database as db
from plugins import load_all_plugins

logging.basicConfig(level=logging.INFO)
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher(storage=MemoryStorage())
scheduler = AsyncIOScheduler(timezone="Asia/Riyadh")

async def main():
    await db.init_db()
    load_all_plugins(dp, bot, scheduler)
    scheduler.start()
    print("✅ بوت النسر يعمل!")
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
'''

# ================================================================
# 2️⃣ config.py
# ================================================================
config_py = '''"""
⚙️ إعدادات البوت
"""

BOT_TOKEN = "9160000564:AAHgBXAlo1HD9h3DzVzhYy76gDpS4PYRdWg"
ADMIN_ID = 799886198  # غيّره لرقمك
PAYMENT_TOKEN = ""
'''

# ================================================================
# 3️⃣ requirements.txt
# ================================================================
requirements_txt = '''aiogram>=3.0.0
apscheduler>=3.10.0
aiosqlite>=0.19.0
'''

# ================================================================
# 4️⃣ database.py
# ================================================================
database_py = '''"""
💾 قاعدة البيانات
"""

import aiosqlite
from datetime import datetime

DB_PATH = "bot.db"
conn = None

async def get_conn():
    global conn
    if conn is None:
        conn = await aiosqlite.connect(DB_PATH)
        conn.row_factory = aiosqlite.Row
    return conn

async def init_db():
    c = await get_conn()
    
    # جدول المستخدمين
    await c.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            username TEXT,
            balance REAL DEFAULT 0,
            points INTEGER DEFAULT 0,
            is_vip INTEGER DEFAULT 0,
            badge TEXT DEFAULT 'bronze',
            level INTEGER DEFAULT 1,
            referral_code TEXT UNIQUE,
            referred_by INTEGER,
            total_earned INTEGER DEFAULT 0,
            total_spent INTEGER DEFAULT 0,
            last_daily_login TEXT,
            daily_points_today INTEGER DEFAULT 0,
            joined_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # جدول الميزات
    await c.execute("""
        CREATE TABLE IF NOT EXISTS features (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE,
            title TEXT,
            description TEXT,
            is_active INTEGER DEFAULT 0,
            category TEXT,
            config TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # جدول القوائم
    await c.execute("""
        CREATE TABLE IF NOT EXISTS menus (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE,
            title TEXT,
            is_active INTEGER DEFAULT 1,
            order_index INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # جدول الأزرار
    await c.execute("""
        CREATE TABLE IF NOT EXISTS buttons (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            menu_id INTEGER,
            text TEXT,
            callback_data TEXT,
            action_type TEXT,
            action_value TEXT,
            order_index INTEGER,
            is_active INTEGER DEFAULT 1,
            FOREIGN KEY (menu_id) REFERENCES menus(id)
        )
    """)
    
    # جدول المهام
    await c.execute("""
        CREATE TABLE IF NOT EXISTS quests (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            description TEXT,
            reward_points INTEGER,
            is_active INTEGER DEFAULT 1,
            reset_type TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # جدول الرسائل
    await c.execute("""
        CREATE TABLE IF NOT EXISTS messages (
            key TEXT PRIMARY KEY,
            text TEXT,
            language TEXT DEFAULT 'ar'
        )
    """)
    
    # جدول الإعدادات
    await c.execute("""
        CREATE TABLE IF NOT EXISTS settings (
            key TEXT PRIMARY KEY,
            value TEXT
        )
    """)
    
    # إدخال بيانات افتراضية
    await c.execute("INSERT OR IGNORE INTO settings(key,value) VALUES('spam_protection','1')")
    await c.execute("INSERT OR IGNORE INTO settings(key,value) VALUES('daily_points_limit','50')")
    
    # قائمة رئيسية افتراضية
    await c.execute("INSERT OR IGNORE INTO menus(name,title,order_index) VALUES('main_menu','القائمة الرئيسية',1)")
    
    await c.commit()
    print("✅ تم تهيئة قاعدة البيانات")

async def get_user(user_id):
    c = await get_conn()
    cur = await c.execute("SELECT balance, points, is_vip FROM users WHERE user_id=?", (user_id,))
    res = await cur.fetchone()
    if not res:
        await c.execute("INSERT INTO users(user_id) VALUES(?)", (user_id,))
        await c.commit()
        return 0, 0, 0
    return res[0], res[1], res[2]

async def get_setting(key, default=None):
    c = await get_conn()
    cur = await c.execute("SELECT value FROM settings WHERE key=?", (key,))
    row = await cur.fetchone()
    return row[0] if row else default
'''

# ================================================================
# 5️⃣ plugins/__init__.py
# ================================================================
plugins_init = '''"""
🦅 نظام Plugins - المكتشف الديناميكي
"""

import importlib
import logging
import os

logger = logging.getLogger(__name__)

PLUGINS = []

def load_all_plugins(dp, bot, scheduler):
    """تحميل كل الـ plugins من المجلدات"""
    loaded = 0
    failed = 0
    
    plugins_dir = os.path.dirname(__file__)
    
    for folder in ['core', 'user', 'admin', 'features']:
        folder_path = os.path.join(plugins_dir, folder)
        if not os.path.exists(folder_path):
            continue
        
        for filename in os.listdir(folder_path):
            if filename.endswith('.py') and not filename.startswith('_'):
                plugin_name = filename[:-3]
                try:
                    module = importlib.import_module(f'plugins.{folder}.{plugin_name}')
                    if hasattr(module, 'setup'):
                        module.setup(dp, bot, scheduler)
                        loaded += 1
                        logger.info(f"✅ {folder}.{plugin_name}")
                except Exception as e:
                    failed += 1
                    logger.error(f"❌ {folder}.{plugin_name}: {e}")
    
    logger.info(f"📊 تم: {loaded} | فشل: {failed}")
'''

# ================================================================
# 6️⃣ plugins/core/__init__.py
# ================================================================
core_init = '''"""
🦅 النواة - دوال أساسية
"""
'''

# ================================================================
# 7️⃣ plugins/core/smart_edit.py
# ================================================================
smart_edit_py = '''"""
✏️ تعديل ذكي - يمنع تراكم الرسائل
"""

from aiogram.types import Message, CallbackQuery

async def smart_edit(call: CallbackQuery, text, reply_markup=None, parse_mode=None):
    """يعدل الرسالة في مكانها"""
    try:
        await call.message.edit_text(text, reply_markup=reply_markup, parse_mode=parse_mode)
    except:
        await call.message.answer(text, reply_markup=reply_markup, parse_mode=parse_mode)

async def smart_step(message: Message, state, text, reply_markup=None, parse_mode=None):
    """يحذف القديمة ويرسل جديدة"""
    data = await state.get_data()
    last_id = data.get('last_msg_id')
    if last_id:
        try:
            await message.bot.delete_message(message.chat.id, last_id)
        except:
            pass
    new_msg = await message.answer(text, reply_markup=reply_markup, parse_mode=parse_mode)
    await state.update_data(last_msg_id=new_msg.message_id)
    return new_msg
'''

# ================================================================
# 8️⃣ plugins/core/dynamic_menu.py
# ================================================================
dynamic_menu_py = '''"""
🎛️ قوائم ديناميكية من قاعدة البيانات
"""

from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
import database as db

async def build_menu(menu_name, user_id=None):
    """بناء قائمة من الأزرار المخزنة في DB"""
    c = await db.get_conn()
    
    # جلب القائمة
    cur = await c.execute("SELECT id FROM menus WHERE name=?", (menu_name,))
    menu = await cur.fetchone()
    if not menu:
        return None
    
    menu_id = menu[0]
    
    # جلب الأزرار
    cur = await c.execute(
        "SELECT text, callback_data, action_type, action_value FROM buttons WHERE menu_id=? AND is_active=1 ORDER BY order_index",
        (menu_id,)
    )
    buttons_data = await cur.fetchall()
    
    if not buttons_data:
        return None
    
    # بناء الأزرار
    kb = []
    for text, callback, action_type, action_value in buttons_data:
        if action_type == 'link':
            kb.append([InlineKeyboardButton(text=text, url=action_value)])
        else:
            kb.append([InlineKeyboardButton(text=text, callback_data=callback)])
    
    return InlineKeyboardMarkup(inline_keyboard=kb)
'''

# ================================================================
# 9️⃣ plugins/core/feature_manager.py
# ================================================================
feature_manager_py = '''"""
🏪 مدير الميزات - تفعيل/تعطيل
"""

import database as db

async def is_feature_active(feature_name):
    """التحقق إذا الميزة مفعّلة"""
    c = await db.get_conn()
    cur = await c.execute("SELECT is_active FROM features WHERE name=?", (feature_name,))
    row = await cur.fetchone()
    return row[0] == 1 if row else False

async def get_active_features(category=None):
    """جلب الميزات المفعّلة"""
    c = await db.get_conn()
    if category:
        cur = await c.execute("SELECT name, title FROM features WHERE is_active=1 AND category=?", (category,))
    else:
        cur = await c.execute("SELECT name, title FROM features WHERE is_active=1")
    return await cur.fetchall()
'''

# ================================================================
# 🔟 plugins/user/__init__.py
# ================================================================
user_init = '''"""
👥 واجهة المستخدم
"""
'''

# ================================================================
# 1️⃣1️⃣ plugins/user/start.py
# ================================================================
start_py = '''"""
🚀 /start - أمر البداية
"""

from aiogram import F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
import database as db
from plugins.core.smart_edit import smart_edit

def setup(dp, bot, scheduler):
    dp.message.register(cmd_start, F.text == "/start")
    dp.callback_query.register(show_main_menu, F.data == "main_menu")

async def cmd_start(message: Message):
    user_id = message.from_user.id
    await db.get_user(user_id)
    
    balance, points, is_vip = await db.get_user(user_id)
    
    text = (
        f"🦅 أهلاً بك {message.from_user.first_name}!\n\n"
        f"💰 الرصيد: {balance} ريال\n"
        f"⭐ النقاط: {points}\n"
        f"👑 VIP: {'نعم' if is_vip else 'لا'}\n\n"
        f"📋 اختر من القائمة:"
    )
    
    # هنا سنستخدم dynamic_menu لاحقاً
    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="💳 رصيدي", callback_data="show_balance")],
        [InlineKeyboardButton(text="📋 مهام اليوم", callback_data="daily_quests")]
    ])
    
    await message.answer(text, reply_markup=kb)

async def show_main_menu(call: CallbackQuery):
    await call.answer()
    balance, points, is_vip = await db.get_user(call.from_user.id)
    text = f"📋 القائمة الرئيسية\n\n💰 {balance} ريال | ⭐ {points} نقطة"
    await smart_edit(call, text)
'''

# ================================================================
# 1️⃣2️⃣ plugins/admin/__init__.py
# ================================================================
admin_init = '''"""
👑 لوحة التحكم
"""
'''

# ================================================================
# 1️⃣3️⃣ plugins/admin/dashboard.py
# ================================================================
dashboard_py = '''"""
📊 لوحة التحكم الرئيسية
"""

from aiogram import F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from config import ADMIN_ID
import database as db
from plugins.core.smart_edit import smart_edit

def setup(dp, bot, scheduler):
    dp.message.register(cmd_admin, F.text == "/admin")
    dp.callback_query.register(show_admin_panel, F.data == "admin_panel")

async def cmd_admin(message: Message):
    if message.from_user.id != ADMIN_ID:
        await message.answer(
            f"🚫 غير مسموح!\n\n"
            f"🆔 رقمك: <code>{message.from_user.id}</code>\n"
            f"⚙️ ADMIN_ID: <code>{ADMIN_ID}</code>\n\n"
            f"💡 ضعه في config.py",
            parse_mode="HTML"
        )
        return
    
    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🎛️ مدير الأزرار", callback_data="admin_buttons")],
        [InlineKeyboardButton(text="📋 مدير القوائم", callback_data="admin_menus")],
        [InlineKeyboardButton(text="🏪 متجر الميزات", callback_data="admin_features")],
        [InlineKeyboardButton(text="👥 مدير المستخدمين", callback_data="admin_users")],
        [InlineKeyboardButton(text="📊 الإحصائيات", callback_data="admin_stats")]
    ])
    
    await message.answer("👑 لوحة التحكم\n\nاختر:", reply_markup=kb)

async def show_admin_panel(call: CallbackQuery):
    await call.answer()
    await smart_edit(call, "👑 لوحة التحكم")
'''

# ================================================================
# إنشاء كل الملفات
# ================================================================

print("🦅 بدء إنشاء بوت النسر...\n")

create_file("main.py", main_py)
create_file("config.py", config_py)
create_file("requirements.txt", requirements_txt)
create_file("database.py", database_py)

create_file("plugins/__init__.py", plugins_init)
create_file("plugins/core/__init__.py", core_init)
create_file("plugins/core/smart_edit.py", smart_edit_py)
create_file("plugins/core/dynamic_menu.py", dynamic_menu_py)
create_file("plugins/core/feature_manager.py", feature_manager_py)

create_file("plugins/user/__init__.py", user_init)
create_file("plugins/user/start.py", start_py)

create_file("plugins/admin/__init__.py", admin_init)
create_file("plugins/admin/dashboard.py", dashboard_py)

print("\n✅ تم إنشاء كل الملفات!")
print("📁 البنية:")
print("  main.py")
print("  config.py")
print("  database.py")
print("  requirements.txt")
print("  plugins/")
print("    ├── core/")
print("    ├── user/")
print("    └── admin/")
print("\n🚀 الآن:")
print("1. عدّل config.py وضع توكن البوت ورقمك")
print("2. شغّل: python main.py")
print("3. أرسل /start في البوت")
