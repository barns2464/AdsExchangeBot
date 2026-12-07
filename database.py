import aiosqlite
from datetime import datetime

# ================== الاتصال بقاعدة البيانات ==================
# ✅ تم إضافة DB_NAME للتوافق مع extras.py
DB_PATH = "bot.db"
DB_NAME = "bot.db"  # ✅ alias للتوافق
conn = None

async def get_conn():
    global conn
    if conn is None:
        conn = await aiosqlite.connect(DB_PATH)
        conn.row_factory = aiosqlite.Row
    return conn

# ================== إنشاء الجداول ==================
async def init_db():
    c = await get_conn()
    
    # جدول المستخدمين
    await c.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            username TEXT,
            balance REAL DEFAULT 0,
            is_vip INTEGER DEFAULT 0,
            points INTEGER DEFAULT 0,
            joined_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # ✅ إضافة عمود is_vip إذا كان الجدول موجوداً بدون هذا العمود
    try:
        await c.execute("ALTER TABLE users ADD COLUMN is_vip INTEGER DEFAULT 0")
    except Exception:
        pass  # العمود موجود بالفعل
    
    # ✅ إضافة عمود points إذا كان الجدول موجوداً بدون هذا العمود
    try:
        await c.execute("ALTER TABLE users ADD COLUMN points INTEGER DEFAULT 0")
    except Exception:
        pass
    
    # جدول المجموعات
    await c.execute("""
        CREATE TABLE IF NOT EXISTS groups (
            chat_id INTEGER PRIMARY KEY,
            title TEXT,
            owner_id INTEGER,
            status INTEGER DEFAULT 0,
            welcome_text TEXT DEFAULT 'أهلاً بك {name} في {group}! 🦅',
            is_protected INTEGER DEFAULT 0,
            is_vip INTEGER DEFAULT 0,
            added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # ✅ إضافة الأعمدة الناقصة للمجموعات
    try:
        await c.execute("ALTER TABLE groups ADD COLUMN owner_id INTEGER")
    except Exception:
        pass
    try:
        await c.execute("ALTER TABLE groups ADD COLUMN welcome_text TEXT DEFAULT 'أهلاً بك {name} في {group}! 🦅'")
    except Exception:
        pass
    try:
        await c.execute("ALTER TABLE groups ADD COLUMN is_protected INTEGER DEFAULT 0")
    except Exception:
        pass
    try:
        await c.execute("ALTER TABLE groups ADD COLUMN is_vip INTEGER DEFAULT 0")
    except Exception:
        pass
    
    # جدول الإعلانات
    await c.execute("""
        CREATE TABLE IF NOT EXISTS ads (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            group_link TEXT,
            text TEXT,
            status INTEGER DEFAULT 0,
            publish_time TEXT DEFAULT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # ✅ إضافة عمود group_link إذا كان ناقصاً
    try:
        await c.execute("ALTER TABLE ads ADD COLUMN group_link TEXT")
    except Exception:
        pass
    
    # جدول المدفوعات
    await c.execute("""
        CREATE TABLE IF NOT EXISTS payments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            amount REAL,
            type TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # جدول الفعاليات
    await c.execute("""
        CREATE TABLE IF NOT EXISTS giveaways (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT,
            prize TEXT,
            is_active INTEGER DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # ✅ إضافة عمود is_active إذا كان ناقصاً
    try:
        await c.execute("ALTER TABLE giveaways ADD COLUMN is_active INTEGER DEFAULT 1")
    except Exception:
        pass
    
    # جدول المشاركين في الفعاليات
    await c.execute("""
        CREATE TABLE IF NOT EXISTS giveaway_participants (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            giveaway_id INTEGER,
            user_id INTEGER
        )
    """)
    
    # ============ الجداول الجديدة ============
    
    # جدول الإعدادات العامة
    await c.execute("""
        CREATE TABLE IF NOT EXISTS settings (
            key TEXT PRIMARY KEY,
            value TEXT
        )
    """)
    
    # جدول باقات VIP
    await c.execute("""
        CREATE TABLE IF NOT EXISTS vip_packages (
            name TEXT PRIMARY KEY,
            price REAL
        )
    """)
    
    # جدول قنوات الاشتراك الإجباري
    await c.execute("""
        CREATE TABLE IF NOT EXISTS force_channels (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            channel_id TEXT,
            channel_link TEXT
        )
    """)
    
    # جدول الرسائل التلقائية
    await c.execute("""
        CREATE TABLE IF NOT EXISTS auto_messages (
            key TEXT PRIMARY KEY,
            value TEXT
        )
    """)
    
    # إدخال إعدادات افتراضية
    await c.execute("INSERT OR IGNORE INTO settings(key,value) VALUES('spam_protection','1')")
    await c.execute("INSERT OR IGNORE INTO settings(key,value) VALUES('points_rate','10')")
    await c.execute("INSERT OR IGNORE INTO settings(key,value) VALUES('commission','10')")
    
    # إدخال باقات VIP افتراضية
    await c.execute("INSERT OR IGNORE INTO vip_packages(name,price) VALUES('أساسية',10)")
    await c.execute("INSERT OR IGNORE INTO vip_packages(name,price) VALUES('متقدمة',25)")
    await c.execute("INSERT OR IGNORE INTO vip_packages(name,price) VALUES('احترافية',50)")
    
    # إدخال رسائل تلقائية افتراضية
    await c.execute("INSERT OR IGNORE INTO auto_messages(key,value) VALUES('welcome','أهلاً بك في بوت النسر! 🦅')")
    await c.execute("INSERT OR IGNORE INTO auto_messages(key,value) VALUES('ad_submitted','تم استلام إعلانك وسيتم مراجعته قريباً ✅')")
    await c.execute("INSERT OR IGNORE INTO auto_messages(key,value) VALUES('group_approved','تم قبول مجموعتك ✅')")
    await c.execute("INSERT OR IGNORE INTO auto_messages(key,value) VALUES('group_rejected','تم رفض طلب مجموعتك ❌')")
    
    await c.commit()
    print("✅ تم تهيئة قاعدة البيانات بنجاح")

# ================================================================
# 🔹 المستخدمون
# ================================================================
async def get_user(user_id):
    """إرجاع (balance, is_vip, points)"""
    c = await get_conn()
    cur = await c.execute(
        "SELECT balance, is_vip, points FROM users WHERE user_id = ?",
        (user_id,)
    )
    res = await cur.fetchone()
    if not res:
        await c.execute("INSERT INTO users (user_id) VALUES (?)", (user_id,))
        await c.commit()
        return 0, 0, 0
    return res[0], res[1], res[2]

async def add_user(user_id, username=None):
    c = await get_conn()
    await c.execute(
        "INSERT OR IGNORE INTO users(user_id, username) VALUES(?,?)",
        (user_id, username)
    )
    await c.commit()

async def add_balance(user_id, amount):
    c = await get_conn()
    await c.execute("UPDATE users SET balance = balance + ? WHERE user_id = ?", (amount, user_id))
    await c.commit()

async def add_points(user_id, points):
    """✅ دالة جديدة مطلوبة في handlers.py"""
    c = await get_conn()
    await c.execute("UPDATE users SET points = points + ? WHERE user_id = ?", (points, user_id))
    await c.commit()

async def update_balance(user_id, amount):
    c = await get_conn()
    await c.execute("UPDATE users SET balance=balance+? WHERE user_id=?", (amount, user_id))
    await c.commit()

async def update_points(user_id, points):
    c = await get_conn()
    await c.execute("UPDATE users SET points=points+? WHERE user_id=?", (points, user_id))
    await c.commit()

async def get_all_users():
    c = await get_conn()
    cur = await c.execute("SELECT user_id FROM users")
    return [r[0] for r in await cur.fetchall()]

# ================================================================
# 🔹 المجموعات
# ================================================================
async def add_group(chat_id, title, owner_id=None):
    c = await get_conn()
    await c.execute(
        "INSERT OR IGNORE INTO groups(chat_id, title, owner_id) VALUES(?,?,?)",
        (chat_id, title, owner_id)
    )
    await c.commit()

async def get_pending_groups():
    c = await get_conn()
    cur = await c.execute("SELECT chat_id, title FROM groups WHERE status = 0")
    return await cur.fetchall()

async def update_group_status(chat_id, status):
    c = await get_conn()
    await c.execute("UPDATE groups SET status = ? WHERE chat_id = ?", (status, chat_id))
    await c.commit()

# ================================================================
# 🔹 الإعلانات
# ================================================================
async def add_ad(user_id, group_link, text):
    """✅ تُرجع ad_id"""
    c = await get_conn()
    cur = await c.execute(
        "INSERT INTO ads(user_id, group_link, text, status) VALUES(?,?,?, 0)",
        (user_id, group_link, text)
    )
    await c.commit()
    return cur.lastrowid

async def get_pending_ads():
    c = await get_conn()
    cur = await c.execute("SELECT id, text FROM ads WHERE status = 0")
    return await cur.fetchall()

async def update_ad_status(ad_id, status):
    c = await get_conn()
    await c.execute("UPDATE ads SET status = ? WHERE id = ?", (status, ad_id))
    await c.commit()

async def approve_ad(ad_id, time):
    c = await get_conn()
    await c.execute("UPDATE ads SET status = 1, publish_time = ? WHERE id = ?", (time, ad_id))
    await c.commit()

async def reject_ad(ad_id):
    c = await get_conn()
    await c.execute("UPDATE ads SET status = 2 WHERE id = ?", (ad_id,))
    await c.commit()

# ================================================================
# 🔹 المدفوعات
# ================================================================
async def add_payment(user_id, amount, ptype):
    c = await get_conn()
    await c.execute(
        "INSERT INTO payments(user_id, amount, type) VALUES(?,?,?)",
        (user_id, amount, ptype)
    )
    await c.commit()

# ================================================================
# 🔹 الفعاليات
# ================================================================
async def create_giveaway(title, prize):
    c = await get_conn()
    await c.execute("INSERT INTO giveaways(title, prize) VALUES(?,?)", (title, prize))
    await c.commit()

async def get_active_giveaways():
    """✅ تُرجع (id, title, prize) للفعاليات النشطة"""
    c = await get_conn()
    cur = await c.execute("SELECT id, title, prize FROM giveaways WHERE is_active = 1")
    return await cur.fetchall()

async def join_giveaway(giveaway_id, user_id):
    c = await get_conn()
    try:
        await c.execute(
            "INSERT INTO giveaway_participants(giveaway_id, user_id) VALUES(?,?)",
            (giveaway_id, user_id)
        )
        await c.commit()
        return True
    except Exception:
        return False

async def get_giveaway_participants(giveaway_id):
    c = await get_conn()
    cur = await c.execute("SELECT user_id FROM giveaway_participants WHERE giveaway_id = ?", (giveaway_id,))
    return await cur.fetchall()

# ================================================================
# 🔹 قنوات الاشتراك الإجباري (مطلوبة في handlers.py)
# ================================================================
async def get_force_channels():
    """✅ تُرجع (channel_id, channel_link)"""
    c = await get_conn()
    cur = await c.execute("SELECT channel_id, channel_link FROM force_channels")
    return await cur.fetchall()

async def get_required_channels():
    """✅ تُرجع قائمة dicts للتوافق مع admin.py"""
    c = await get_conn()
    cur = await c.execute("SELECT id, channel_id, channel_link FROM force_channels")
    rows = await cur.fetchall()
    return [{"id": r[0], "title": r[1], "link": r[2]} for r in rows]

async def add_required_channel(link):
    c = await get_conn()
    await c.execute("INSERT INTO force_channels(channel_id, channel_link) VALUES(?,?)", (link, link))
    await c.commit()

async def remove_required_channel(ch_id):
    c = await get_conn()
    await c.execute("DELETE FROM force_channels WHERE id = ?", (ch_id,))
    await c.commit()

# ================================================================
# 🔹 إعدادات المجموعة (مطلوبة في extras.py)
# ================================================================
async def get_group_settings(chat_id):
    """✅ تُرجع (welcome_text, is_protected) أو None"""
    c = await get_conn()
    cur = await c.execute(
        "SELECT welcome_text, is_protected FROM groups WHERE chat_id = ?",
        (chat_id,)
    )
    return await cur.fetchone()

async def get_group_welcome(chat_id):
    """✅ تُرجع نص الترحيب فقط"""
    c = await get_conn()
    cur = await c.execute(
        "SELECT welcome_text FROM groups WHERE chat_id = ? AND status = 1",
        (chat_id,)
    )
    row = await cur.fetchone()
    return row[0] if row else None

# ================================================================
# 🔹 الإعدادات العامة
# ================================================================
async def get_setting(key, default=None):
    c = await get_conn()
    cur = await c.execute("SELECT value FROM settings WHERE key = ?", (key,))
    row = await cur.fetchone()
    if row:
        val = row[0]
        try:
            return int(val)
        except (ValueError, TypeError):
            try:
                return float(val)
            except (ValueError, TypeError):
                return val
    return default

async def set_setting(key, value):
    c = await get_conn()
    await c.execute(
        "INSERT INTO settings(key,value) VALUES(?,?) "
        "ON CONFLICT(key) DO UPDATE SET value = excluded.value",
        (key, str(value))
    )
    await c.commit()

# ================================================================
# 🔹 إحصائيات البوت
# ================================================================
async def get_bot_stats():
    c = await get_conn()
    users = (await c.execute("SELECT COUNT(*) FROM users")).fetchone()[0]
    groups = (await c.execute("SELECT COUNT(*) FROM groups WHERE status = 1")).fetchone()[0]
    ads = (await c.execute("SELECT COUNT(*) FROM ads WHERE status = 1")).fetchone()[0]
    earnings = (await c.execute("SELECT COALESCE(SUM(amount), 0) FROM payments")).fetchone()[0]
    giveaways = (await c.execute("SELECT COUNT(*) FROM giveaways")).fetchone()[0]
    return {
        "users": users,
        "groups": groups,
        "ads": ads,
        "earnings": earnings,
        "giveaways": giveaways
    }

# ================================================================
# 🔹 باقات VIP
# ================================================================
async def get_vip_packages():
    c = await get_conn()
    cur = await c.execute("SELECT name, price FROM vip_packages")
    return [{"name": r[0], "price": r[1]} for r in await cur.fetchall()]

async def set_vip_price(name, price):
    c = await get_conn()
    await c.execute(
        "INSERT INTO vip_packages(name,price) VALUES(?,?) "
        "ON CONFLICT(name) DO UPDATE SET price = excluded.price",
        (name, price)
    )
    await c.commit()

# ================================================================
# 🔹 الرسائل التلقائية
# ================================================================
async def get_auto_messages():
    c = await get_conn()
    cur = await c.execute("SELECT key, value FROM auto_messages")
    return {r[0]: r[1] for r in await cur.fetchall()}

async def get_auto_message(key):
    c = await get_conn()
    cur = await c.execute("SELECT value FROM auto_messages WHERE key = ?", (key,))
    row = await cur.fetchone()
    return row[0] if row else None

async def set_auto_message(key, value):
    c = await get_conn()
    await c.execute(
        "INSERT INTO auto_messages(key,value) VALUES(?,?) "
        "ON CONFLICT(key) DO UPDATE SET value = excluded.value",
        (key, value)
    )
    await c.commit()
