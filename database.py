import aiosqlite
from datetime import datetime

# ================== الاتصال بقاعدة البيانات ==================
DB_PATH = "bot.db"
DB_NAME = "bot.db"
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
    
    # ================= جدول المستخدمين =================
    await c.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            username TEXT,
            balance REAL DEFAULT 0,
            is_vip INTEGER DEFAULT 0,
            points INTEGER DEFAULT 0,
            referral_code TEXT UNIQUE,
            referred_by INTEGER DEFAULT NULL,
            total_earned INTEGER DEFAULT 0,
            total_spent INTEGER DEFAULT 0,
            badge TEXT DEFAULT 'bronze',
            level INTEGER DEFAULT 1,
            xp INTEGER DEFAULT 0,
            last_daily_login TEXT DEFAULT NULL,
            daily_points_today INTEGER DEFAULT 0,
            joined_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    for col, default in [
        ("referral_code", None), ("referred_by", None),
        ("total_earned", 0), ("total_spent", 0),
        ("badge", "'bronze'"), ("level", 1), ("xp", 0),
        ("last_daily_login", None), ("daily_points_today", 0)
    ]:
        try:
            if default is None:
                await c.execute(f"ALTER TABLE users ADD COLUMN {col} TEXT")
            elif isinstance(default, int):
                await c.execute(f"ALTER TABLE users ADD COLUMN {col} INTEGER DEFAULT {default}")
            else:
                await c.execute(f"ALTER TABLE users ADD COLUMN {col} {default}")
        except Exception:
            pass
    
    # ================= جدول المجموعات =================
    await c.execute("""
        CREATE TABLE IF NOT EXISTS groups (
            chat_id INTEGER PRIMARY KEY,
            title TEXT,
            owner_id INTEGER,
            status INTEGER DEFAULT 0,
            welcome_text TEXT DEFAULT 'أهلاً بك {name} في {group}! 🦅',
            is_protected INTEGER DEFAULT 0,
            is_vip INTEGER DEFAULT 0,
            type TEXT DEFAULT 'group',
            username TEXT,
            added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    for col, typ in [("owner_id","INTEGER"),("welcome_text","TEXT"),
                     ("is_protected","INTEGER DEFAULT 0"),("is_vip","INTEGER DEFAULT 0"),
                     ("type","TEXT DEFAULT 'group'"),("username","TEXT")]:
        try:
            await c.execute(f"ALTER TABLE groups ADD COLUMN {col} {typ}")
        except Exception:
            pass
    
    # ================= جدول الإعلانات =================
    await c.execute("""
        CREATE TABLE IF NOT EXISTS ads (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            group_link TEXT,
            text TEXT,
            status INTEGER DEFAULT 0,
            publish_time TEXT DEFAULT NULL,
            scheduled_time TEXT DEFAULT NULL,
            broadcast_type TEXT DEFAULT 'all',
            target_count INTEGER DEFAULT 0,
            points_cost INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    for col, typ in [("group_link","TEXT"),("scheduled_time","TEXT"),
                     ("broadcast_type","TEXT DEFAULT 'all'"),
                     ("target_count","INTEGER DEFAULT 0"),
                     ("points_cost","INTEGER DEFAULT 0")]:
        try:
            await c.execute(f"ALTER TABLE ads ADD COLUMN {col} {typ}")
        except Exception:
            pass
    
    # ================= جدول المدفوعات =================
    await c.execute("""
        CREATE TABLE IF NOT EXISTS payments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            amount REAL,
            type TEXT,
            status TEXT DEFAULT 'pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    try:
        await c.execute("ALTER TABLE payments ADD COLUMN status TEXT DEFAULT 'pending'")
    except Exception:
        pass
    
    # ================= جدول الفعاليات =================
    await c.execute("""
        CREATE TABLE IF NOT EXISTS giveaways (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT,
            prize TEXT,
            is_active INTEGER DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    try:
        await c.execute("ALTER TABLE giveaways ADD COLUMN is_active INTEGER DEFAULT 1")
    except Exception:
        pass
    
    # ================= جدول المشاركين =================
    await c.execute("""
        CREATE TABLE IF NOT EXISTS giveaway_participants (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            giveaway_id INTEGER,
            user_id INTEGER
        )
    """)
    
    # ================= جدول الإعدادات العامة =================
    await c.execute("""
        CREATE TABLE IF NOT EXISTS settings (
            key TEXT PRIMARY KEY,
            value TEXT
        )
    """)
    
    # ================= جدول باقات VIP =================
    await c.execute("""
        CREATE TABLE IF NOT EXISTS vip_packages (
            name TEXT PRIMARY KEY,
            price REAL
        )
    """)
    
    # ================= جدول قنوات الاشتراك الإجباري =================
    await c.execute("""
        CREATE TABLE IF NOT EXISTS force_channels (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            channel_id TEXT,
            channel_link TEXT
        )
    """)
    
    # ================= جدول الرسائل التلقائية =================
    await c.execute("""
        CREATE TABLE IF NOT EXISTS auto_messages (
            key TEXT PRIMARY KEY,
            value TEXT
        )
    """)
    
    # ============ 🆕 جداول نظام النقاط والإحالة ============
    
    await c.execute("""
        CREATE TABLE IF NOT EXISTS points_transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            amount INTEGER,
            type TEXT,
            reason TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    await c.execute("""
        CREATE TABLE IF NOT EXISTS referrals (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            referrer_id INTEGER,
            referred_id INTEGER UNIQUE,
            reward_given INTEGER DEFAULT 0,
            active_reward_given INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    await c.execute("""
        CREATE TABLE IF NOT EXISTS daily_quests (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            quest_type TEXT,
            completed INTEGER DEFAULT 0,
            date TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    await c.execute("""
        CREATE TABLE IF NOT EXISTS user_badges (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            badge TEXT,
            earned_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    await c.execute("""
        CREATE TABLE IF NOT EXISTS broadcast_schedule (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ad_id INTEGER,
            scheduled_time TEXT,
            target_type TEXT DEFAULT 'all',
            target_count INTEGER DEFAULT 0,
            status TEXT DEFAULT 'pending',
            sent_count INTEGER DEFAULT 0,
            failed_count INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    await c.execute("""
        CREATE TABLE IF NOT EXISTS broadcast_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ad_id INTEGER,
            chat_id INTEGER,
            chat_type TEXT,
            chat_title TEXT,
            status TEXT DEFAULT 'sent',
            sent_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    await c.execute("""
        CREATE TABLE IF NOT EXISTS payment_settings (
            key TEXT PRIMARY KEY,
            value TEXT
        )
    """)
    
    await c.execute("""
        CREATE TABLE IF NOT EXISTS payment_orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            amount REAL,
            method TEXT,
            proof TEXT,
            status TEXT DEFAULT 'pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # ============ 🆕🆕 جداول الإعلانات التجارية والتبادل ============
    
    # جدول الإعلانات التجارية
    await c.execute("""
        CREATE TABLE IF NOT EXISTS commercial_ads (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            content_type TEXT,
            content_file_id TEXT,
            content_text TEXT,
            duration TEXT,
            target_audience TEXT,
            schedule_time TEXT,
            repeat_type TEXT DEFAULT 'once',
            price_stars INTEGER,
            price_money REAL,
            status TEXT DEFAULT 'pending',
            views INTEGER DEFAULT 0,
            clicks INTEGER DEFAULT 0,
            channels_published INTEGER DEFAULT 0,
            total_channels INTEGER DEFAULT 0,
            coupon_code TEXT,
            discount_percent INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # جدول تبادل المتابعين
    await c.execute("""
        CREATE TABLE IF NOT EXISTS exchange_ads (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            channel_id INTEGER,
            channel_type TEXT,
            channel_size INTEGER DEFAULT 0,
            ad_text TEXT,
            ad_link TEXT,
            status TEXT DEFAULT 'pending',
            exchange_points INTEGER DEFAULT 0,
            batch_id INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # جدول التحقق من المنشورات
    await c.execute("""
        CREATE TABLE IF NOT EXISTS verification_posts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            channel_id INTEGER,
            post_link TEXT,
            verified INTEGER DEFAULT 0,
            verified_at TIMESTAMP,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # جدول مجموعات البث (Batch)
    await c.execute("""
        CREATE TABLE IF NOT EXISTS broadcast_batches (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            scheduled_time TEXT,
            total_ads INTEGER DEFAULT 0,
            total_channels INTEGER DEFAULT 0,
            status TEXT DEFAULT 'pending',
            sent_count INTEGER DEFAULT 0,
            failed_count INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # جدول كوبونات الخصم
    await c.execute("""
        CREATE TABLE IF NOT EXISTS coupons (
            code TEXT PRIMARY KEY,
            discount_percent INTEGER,
            max_uses INTEGER DEFAULT 0,
            used_count INTEGER DEFAULT 0,
            is_active INTEGER DEFAULT 1,
            expires_at TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # جدول معلومات المطور
    await c.execute("""
        CREATE TABLE IF NOT EXISTS developer_info (
            key TEXT PRIMARY KEY,
            value TEXT
        )
    """)
    
    # جدول إعدادات الإعلانات التجارية
    await c.execute("""
        CREATE TABLE IF NOT EXISTS commercial_settings (
            key TEXT PRIMARY KEY,
            value TEXT
        )
    """)
    
    # ============ إدخال بيانات افتراضية ============
    
    # إعدادات عامة
    defaults = {
        'spam_protection': '1', 'points_rate': '10', 'commission': '10',
        'daily_points_limit': '50', 'payment_enabled': '0',
        'points_per_referral': '20', 'points_per_join': '10',
        'points_per_daily': '2', 'points_per_ad': '10',
        'points_per_subscribe': '5', 'broadcast_cost_per_10': '100',
        'broadcast_cost_per_50': '400', 'broadcast_cost_all': '1000',
        'vip_points_cost': '500', 'vip_money_cost': '30',
        'stars_cost': '100',
        # 🆕 إعدادات الإعلانات والتبادل
        'commercial_ads_enabled': '1',
        'exchange_enabled': '1',
        'batch_interval_hours': '6',
        'min_channel_size': '100',
        'points_per_100_sub': '10'
    }
    for k, v in defaults.items():
        await c.execute("INSERT OR IGNORE INTO settings(key,value) VALUES(?,?)", (k, v))
    
    # إعدادات الدفع
    payment_defaults = {
        'payment_enabled': '0',
        'stars_enabled': '0',
        'bank_transfer_enabled': '0',
        'bank_account': '',
        'admin_payment_chat': ''
    }
    for k, v in payment_defaults.items():
        await c.execute("INSERT OR IGNORE INTO payment_settings(key,value) VALUES(?,?)", (k, v))
    
    # 🆕 إعدادات الإعلانات التجارية
    commercial_defaults = {
        'bronze_price': '50',
        'silver_price': '150',
        'gold_price': '350',
        'diamond_price': '800'
    }
    for k, v in commercial_defaults.items():
        await c.execute("INSERT OR IGNORE INTO commercial_settings(key,value) VALUES(?,?)", (k, v))
    
    # 🆕 معلومات المطور الافتراضية
    developer_defaults = {
        'developer_name': 'أبو وعد',
        'developer_username': '@your_username',
        'developer_bio': 'مطور بوتات تليجرام',
        'contact_method': 'تواصل عبر: @your_username',
        'bot_design_service': 'نعم، نقدم خدمة تصميم بوتات تليجرام احترافية'
    }
    for k, v in developer_defaults.items():
        await c.execute("INSERT OR IGNORE INTO developer_info(key,value) VALUES(?,?)", (k, v))
    
    # باقات VIP
    await c.execute("INSERT OR IGNORE INTO vip_packages(name,price) VALUES('أساسية',10)")
    await c.execute("INSERT OR IGNORE INTO vip_packages(name,price) VALUES('متقدمة',25)")
    await c.execute("INSERT OR IGNORE INTO vip_packages(name,price) VALUES('احترافية',50)")
    
    # 🆕 كوبون ترحيبي
    await c.execute("INSERT OR IGNORE INTO coupons(code, discount_percent, max_uses) VALUES('WELCOME10', 10, 100)")
    
    # رسائل تلقائية
    msgs = {
        'welcome': 'أهلاً بك في بوت النسر! 🦅',
        'ad_submitted': 'تم استلام إعلانك وسيتم مراجعته قريباً ✅',
        'group_approved': 'تم قبول مجموعتك ✅',
        'group_rejected': 'تم رفض طلب مجموعتك ❌',
        'referral_success': '🎉 تم منحك {points} نقطة لدعوة صديق!',
        'daily_bonus': '🎁 مكافأة الدخول اليومي: {points} نقطة',
        'points_earned': '⭐ تم إضافة {points} نقطة! السبب: {reason}',
        'points_spent': '💸 تم خصم {points} نقطة! السبب: {reason}',
        'broadcast_scheduled': '⏰ تم جدولة إعلانك في {time}',
        'badge_earned': '🏅 مبروك! حصلت على وسام {badge}!',
        # 🆕 رسائل جديدة
        'commercial_ad_received': '📢 تم استلام إعلانك التجاري وسيتم مراجعته',
        'exchange_ad_received': '🔄 تم تسجيل إعلانك في قائمة التبادل',
        'exchange_verified': '✅ تم التحقق من منشورك! حصلت على {points} نقطة',
        'commercial_ad_approved': '✅ تم قبول إعلانك التجاري وبدأ البث',
        'commercial_ad_rejected': '❌ تم رفض إعلانك التجاري'
    }
    for k, v in msgs.items():
        await c.execute("INSERT OR IGNORE INTO auto_messages(key,value) VALUES(?,?)", (k, v))
    
    await c.commit()
    print("✅ تم تهيئة قاعدة البيانات بنجاح")

# ================================================================
# 🔹 المستخدمون
# ================================================================
async def get_user(user_id):
    c = await get_conn()
    cur = await c.execute(
        "SELECT balance, is_vip, points FROM users WHERE user_id = ?", (user_id,)
    )
    res = await cur.fetchone()
    if not res:
        await c.execute("INSERT INTO users (user_id) VALUES (?)", (user_id,))
        await c.commit()
        return 0, 0, 0
    return res[0], res[1], res[2]

async def get_user_full(user_id):
    c = await get_conn()
    cur = await c.execute("SELECT * FROM users WHERE user_id = ?", (user_id,))
    return await cur.fetchone()

async def add_user(user_id, username=None, referral_code=None):
    c = await get_conn()
    await c.execute(
        "INSERT OR IGNORE INTO users(user_id, username, referral_code) VALUES(?,?,?)",
        (user_id, username, referral_code)
    )
    await c.commit()

async def add_balance(user_id, amount):
    c = await get_conn()
    await c.execute("UPDATE users SET balance = balance + ? WHERE user_id = ?", (amount, user_id))
    await c.commit()

async def add_points(user_id, points):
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
# 🔹 نظام النقاط
# ================================================================
async def earn_points(user_id, amount, reason="مكافأة"):
    c = await get_conn()
    
    cur = await c.execute(
        "SELECT daily_points_today FROM users WHERE user_id = ?", (user_id,)
    )
    row = await cur.fetchone()
    current_daily = row[0] if row else 0
    
    daily_limit = await get_setting("daily_points_limit", 50)
    if current_daily + amount > daily_limit:
        amount = daily_limit - current_daily
        if amount <= 0:
            return 0
    
    await c.execute(
        "UPDATE users SET points = points + ?, total_earned = total_earned + ?, "
        "daily_points_today = daily_points_today + ? WHERE user_id = ?",
        (amount, amount, amount, user_id)
    )
    
    await c.execute(
        "INSERT INTO points_transactions(user_id, amount, type, reason) VALUES(?,?,?,?)",
        (user_id, amount, "earned", reason)
    )
    
    await update_badge(user_id)
    await update_level(user_id)
    
    await c.commit()
    return amount

async def spend_points(user_id, amount, reason="استخدام"):
    c = await get_conn()
    cur = await c.execute("SELECT points FROM users WHERE user_id = ?", (user_id,))
    row = await cur.fetchone()
    if not row or row[0] < amount:
        return False
    
    await c.execute(
        "UPDATE users SET points = points - ?, total_spent = total_spent + ? WHERE user_id = ?",
        (amount, amount, user_id)
    )
    await c.execute(
        "INSERT INTO points_transactions(user_id, amount, type, reason) VALUES(?,?,?,?)",
        (user_id, amount, "spent", reason)
    )
    await c.commit()
    return True

async def get_points_balance(user_id):
    c = await get_conn()
    cur = await c.execute("SELECT points FROM users WHERE user_id = ?", (user_id,))
    row = await cur.fetchone()
    return row[0] if row else 0

async def get_points_history(user_id, limit=20):
    c = await get_conn()
    cur = await c.execute(
        "SELECT amount, type, reason, created_at FROM points_transactions "
        "WHERE user_id = ? ORDER BY id DESC LIMIT ?",
        (user_id, limit)
    )
    return await cur.fetchall()

async def reset_daily_points():
    c = await get_conn()
    await c.execute("UPDATE users SET daily_points_today = 0")
    await c.commit()

# ================================================================
# 🔹 نظام الإحالة
# ================================================================
async def generate_referral_code(user_id):
    import random, string
    code = "REF_" + ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))
    c = await get_conn()
    await c.execute(
        "UPDATE users SET referral_code = ? WHERE user_id = ?", (code, user_id)
    )
    await c.commit()
    return code

async def get_referral_code(user_id):
    c = await get_conn()
    cur = await c.execute("SELECT referral_code FROM users WHERE user_id = ?", (user_id,))
    row = await cur.fetchone()
    if row and row[0]:
        return row[0]
    return await generate_referral_code(user_id)

async def process_referral(new_user_id, referrer_id):
    c = await get_conn()
    
    cur = await c.execute(
        "SELECT id FROM referrals WHERE referred_id = ?", (new_user_id,)
    )
    if await cur.fetchone():
        return False, "تم استخدام هذا الكود مسبقاً"
    
    if new_user_id == referrer_id:
        return False, "لا يمكنك دعوة نفسك"
    
    await c.execute(
        "INSERT INTO referrals(referrer_id, referred_id) VALUES(?,?)",
        (referrer_id, new_user_id)
    )
    
    await c.execute(
        "UPDATE users SET referred_by = ? WHERE user_id = ?",
        (referrer_id, new_user_id)
    )
    
    points_per_join = await get_setting("points_per_join", 10)
    await earn_points(new_user_id, points_per_join, "مكافأة الانضمام")
    
    points_per_referral = await get_setting("points_per_referral", 20)
    await earn_points(referrer_id, points_per_referral, f"دعوة مستخدم جديد #{new_user_id}")
    
    await c.commit()
    return True, "تمت الإحالة بنجاح"

async def get_referral_stats(user_id):
    c = await get_conn()
    cur = await c.execute(
        "SELECT COUNT(*) as total, "
        "SUM(CASE WHEN reward_given=1 THEN 1 ELSE 0 END) as rewarded "
        "FROM referrals WHERE referrer_id = ?", (user_id,)
    )
    return await cur.fetchone()

# ================================================================
# 🔹 المهام اليومية
# ================================================================
async def get_daily_quests(user_id):
    c = await get_conn()
    today = datetime.now().strftime("%Y-%m-%d")
    cur = await c.execute(
        "SELECT quest_type, completed FROM daily_quests WHERE user_id = ? AND date = ?",
        (user_id, today)
    )
    rows = await cur.fetchall()
    quests = {r[0]: r[1] for r in rows}
    
    default_quests = {
        'daily_login': 0, 'send_ad': 0, 'invite_friend': 0, 'subscribe_channel': 0
    }
    for q, v in default_quests.items():
        if q not in quests:
            quests[q] = v
    return quests

async def complete_quest(user_id, quest_type):
    c = await get_conn()
    today = datetime.now().strftime("%Y-%m-%d")
    
    cur = await c.execute(
        "SELECT completed FROM daily_quests WHERE user_id = ? AND quest_type = ? AND date = ?",
        (user_id, quest_type, today)
    )
    row = await cur.fetchone()
    
    if row and row[0] == 1:
        return False, "تم إكمال هذه المهمة اليوم"
    
    if row:
        await c.execute(
            "UPDATE daily_quests SET completed = 1 WHERE user_id = ? AND quest_type = ? AND date = ?",
            (user_id, quest_type, today)
        )
    else:
        await c.execute(
            "INSERT INTO daily_quests(user_id, quest_type, completed, date) VALUES(?,?,1,?)",
            (user_id, quest_type, today)
        )
    
    rewards = {
        'daily_login': 2, 'send_ad': 10, 'invite_friend': 20, 'subscribe_channel': 5
    }
    points = rewards.get(quest_type, 1)
    await earn_points(user_id, points, f"مهمة يومية: {quest_type}")
    
    await c.commit()
    return True, points

async def check_all_quests_done(user_id):
    c = await get_conn()
    today = datetime.now().strftime("%Y-%m-%d")
    cur = await c.execute(
        "SELECT COUNT(*) FROM daily_quests WHERE user_id = ? AND date = ? AND completed = 0",
        (user_id, today)
    )
    row = await cur.fetchone()
    return row[0] == 0

# ================================================================
# 🔹 الأوسمة والمستويات
# ================================================================
async def calculate_badge(user_id):
    c = await get_conn()
    cur = await c.execute("SELECT total_earned FROM users WHERE user_id = ?", (user_id,))
    row = await cur.fetchone()
    if not row:
        return 'bronze'
    
    earned = row[0]
    if earned >= 5000:
        return 'diamond'
    elif earned >= 2000:
        return 'gold'
    elif earned >= 500:
        return 'silver'
    else:
        return 'bronze'

async def update_badge(user_id):
    c = await get_conn()
    new_badge = await calculate_badge(user_id)
    await c.execute("UPDATE users SET badge = ? WHERE user_id = ?", (new_badge, user_id))
    
    cur = await c.execute(
        "SELECT badge FROM user_badges WHERE user_id = ? ORDER BY id DESC LIMIT 1", (user_id,)
    )
    row = await cur.fetchone()
    if not row or row[0] != new_badge:
        await c.execute(
            "INSERT INTO user_badges(user_id, badge) VALUES(?,?)", (user_id, new_badge)
        )
    await c.commit()
    return new_badge

async def get_badge_info(badge):
    badges = {
        'bronze': {'emoji': '🥉', 'name': 'برونزي', 'min': 0},
        'silver': {'emoji': '🥈', 'name': 'فضي', 'min': 500},
        'gold': {'emoji': '🥇', 'name': 'ذهبي', 'min': 2000},
        'diamond': {'emoji': '💎', 'name': 'ماسي', 'min': 5000}
    }
    return badges.get(badge, badges['bronze'])

async def calculate_level(user_id):
    c = await get_conn()
    cur = await c.execute("SELECT xp FROM users WHERE user_id = ?", (user_id,))
    row = await cur.fetchone()
    xp = row[0] if row else 0
    return max(1, (xp // 100) + 1)

async def update_level(user_id):
    c = await get_conn()
    new_level = await calculate_level(user_id)
    await c.execute("UPDATE users SET level = ? WHERE user_id = ?", (new_level, user_id))
    await c.commit()
    return new_level

async def add_xp(user_id, amount):
    c = await get_conn()
    await c.execute("UPDATE users SET xp = xp + ? WHERE user_id = ?", (amount, user_id))
    await c.commit()

# ================================================================
# 🔹 جدولة البث
# ================================================================
async def schedule_broadcast(ad_id, scheduled_time, target_type='all', target_count=0):
    c = await get_conn()
    cur = await c.execute(
        """INSERT INTO broadcast_schedule 
           (ad_id, scheduled_time, target_type, target_count, status) 
           VALUES(?,?,?,?, 'pending')""",
        (ad_id, scheduled_time, target_type, target_count)
    )
    await c.commit()
    return cur.lastrowid

async def get_pending_broadcasts():
    c = await get_conn()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cur = await c.execute(
        """SELECT bs.id, bs.ad_id, bs.scheduled_time, bs.target_type, bs.target_count,
                  a.text, a.user_id, u.username
           FROM broadcast_schedule bs
           JOIN ads a ON bs.ad_id = a.id
           LEFT JOIN users u ON a.user_id = u.user_id
           WHERE bs.status = 'pending' AND bs.scheduled_time <= ?
           ORDER BY bs.scheduled_time ASC""",
        (now,)
    )
    return await cur.fetchall()

async def get_all_scheduled_broadcasts():
    c = await get_conn()
    cur = await c.execute(
        """SELECT bs.id, bs.ad_id, bs.scheduled_time, bs.target_type, 
                  bs.target_count, bs.status, bs.sent_count, bs.failed_count,
                  a.text, u.username
           FROM broadcast_schedule bs
           JOIN ads a ON bs.ad_id = a.id
           LEFT JOIN users u ON a.user_id = u.user_id
           ORDER BY bs.scheduled_time DESC"""
    )
    return await cur.fetchall()

async def update_broadcast_status(broadcast_id, status, sent=0, failed=0):
    c = await get_conn()
    await c.execute(
        """UPDATE broadcast_schedule 
           SET status = ?, sent_count = sent_count + ?, failed_count = failed_count + ?
           WHERE id = ?""",
        (status, sent, failed, broadcast_id)
    )
    await c.commit()

async def add_broadcast_log(ad_id, chat_id, chat_type, chat_title, status="sent"):
    c = await get_conn()
    await c.execute(
        """INSERT INTO broadcast_log 
           (ad_id, chat_id, chat_type, chat_title, status) 
           VALUES(?,?,?,?,?)""",
        (ad_id, chat_id, chat_type, chat_title, status)
    )
    await c.commit()

async def get_broadcast_stats(ad_id):
    c = await get_conn()
    cur = await c.execute(
        """SELECT 
            COUNT(*) as total,
            SUM(CASE WHEN status='sent' THEN 1 ELSE 0 END) as sent,
            SUM(CASE WHEN status='failed' THEN 1 ELSE 0 END) as failed
           FROM broadcast_log WHERE ad_id=?""",
        (ad_id,)
    )
    return await cur.fetchone()

# ================================================================
# 🔹 المجموعات
# ================================================================
async def add_group_with_type(chat_id, title, owner_id, chat_type="group", username=None):
    c = await get_conn()
    await c.execute(
        """INSERT OR IGNORE INTO groups 
           (chat_id, title, owner_id, type, username, status) 
           VALUES(?,?,?,?,?,0)""",
        (chat_id, title, owner_id, chat_type, username)
    )
    await c.commit()

async def add_group(chat_id, title, owner_id=None):
    c = await get_conn()
    await c.execute(
        "INSERT OR IGNORE INTO groups(chat_id, title, owner_id) VALUES(?,?,?)",
        (chat_id, title, owner_id)
    )
    await c.commit()

async def get_pending_groups():
    c = await get_conn()
    cur = await c.execute(
        "SELECT chat_id, title, type, username FROM groups WHERE status = 0"
    )
    return await cur.fetchall()

async def get_pending_groups_by_type(chat_type=None):
    c = await get_conn()
    if chat_type:
        cur = await c.execute(
            "SELECT chat_id, title, type, username FROM groups WHERE status=0 AND type=?",
            (chat_type,)
        )
    else:
        cur = await c.execute(
            "SELECT chat_id, title, type, username FROM groups WHERE status=0"
        )
    return await cur.fetchall()

async def get_approved_chats(chat_type=None):
    c = await get_conn()
    if chat_type:
        cur = await c.execute(
            "SELECT chat_id, title, type FROM groups WHERE status=1 AND type=?",
            (chat_type,)
        )
    else:
        cur = await c.execute(
            "SELECT chat_id, title, type FROM groups WHERE status=1"
        )
    return await cur.fetchall()

async def update_group_status(chat_id, status):
    c = await get_conn()
    await c.execute("UPDATE groups SET status = ? WHERE chat_id = ?", (status, chat_id))
    await c.commit()

# ================================================================
# 🔹 الإعلانات العادية
# ================================================================
async def add_ad(user_id, group_link, text):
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

async def get_ad_by_id(ad_id):
    c = await get_conn()
    cur = await c.execute("SELECT * FROM ads WHERE id = ?", (ad_id,))
    return await cur.fetchone()

async def get_user_ads(user_id):
    c = await get_conn()
    cur = await c.execute(
        "SELECT id, text, status, created_at FROM ads WHERE user_id = ? ORDER BY id DESC",
        (user_id,)
    )
    return await cur.fetchall()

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

async def get_payment_setting(key, default="0"):
    c = await get_conn()
    cur = await c.execute("SELECT value FROM payment_settings WHERE key = ?", (key,))
    row = await cur.fetchone()
    return row[0] if row else default

async def set_payment_setting(key, value):
    c = await get_conn()
    await c.execute(
        """INSERT INTO payment_settings(key,value) VALUES(?,?) 
           ON CONFLICT(key) DO UPDATE SET value = excluded.value""",
        (key, str(value))
    )
    await c.commit()

async def add_payment_order(user_id, amount, method, proof=None):
    c = await get_conn()
    cur = await c.execute(
        """INSERT INTO payment_orders(user_id, amount, method, proof) 
           VALUES(?,?,?,?)""",
        (user_id, amount, method, proof)
    )
    await c.commit()
    return cur.lastrowid

async def get_pending_payment_orders():
    c = await get_conn()
    cur = await c.execute(
        """SELECT po.id, po.user_id, po.amount, po.method, po.proof, po.created_at,
                  u.username
           FROM payment_orders po
           LEFT JOIN users u ON po.user_id = u.user_id
           WHERE po.status = 'pending'
           ORDER BY po.created_at DESC"""
    )
    return await cur.fetchall()

async def update_payment_order(order_id, status):
    c = await get_conn()
    await c.execute(
        "UPDATE payment_orders SET status = ? WHERE id = ?", (status, order_id)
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
    cur = await c.execute(
        "SELECT user_id FROM giveaway_participants WHERE giveaway_id = ?", (giveaway_id,)
    )
    return await cur.fetchall()

# ================================================================
# 🔹 قنوات الاشتراك الإجباري
# ================================================================
async def get_force_channels():
    c = await get_conn()
    cur = await c.execute("SELECT channel_id, channel_link FROM force_channels")
    return await cur.fetchall()

async def get_required_channels():
    c = await get_conn()
    cur = await c.execute("SELECT id, channel_id, channel_link FROM force_channels")
    rows = await cur.fetchall()
    return [{"id": r[0], "title": r[1], "link": r[2]} for r in rows]

async def add_required_channel(link):
    c = await get_conn()
    await c.execute(
        "INSERT INTO force_channels(channel_id, channel_link) VALUES(?,?)", (link, link)
    )
    await c.commit()

async def remove_required_channel(ch_id):
    c = await get_conn()
    await c.execute("DELETE FROM force_channels WHERE id = ?", (ch_id,))
    await c.commit()

# ================================================================
# 🔹 إعدادات المجموعة
# ================================================================
async def get_group_settings(chat_id):
    c = await get_conn()
    cur = await c.execute(
        "SELECT welcome_text, is_protected FROM groups WHERE chat_id = ?", (chat_id,)
    )
    return await cur.fetchone()

async def get_group_welcome(chat_id):
    c = await get_conn()
    cur = await c.execute(
        "SELECT welcome_text FROM groups WHERE chat_id = ? AND status = 1", (chat_id,)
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
        """INSERT INTO settings(key,value) VALUES(?,?) 
           ON CONFLICT(key) DO UPDATE SET value = excluded.value""",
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
    total_points = (await c.execute("SELECT COALESCE(SUM(points),0) FROM users")).fetchone()[0]
    return {
        "users": users, "groups": groups, "ads": ads,
        "earnings": earnings, "giveaways": giveaways,
        "total_points": total_points
    }

async def get_top_users(limit=10):
    c = await get_conn()
    cur = await c.execute(
        "SELECT user_id, username, points, badge, level FROM users "
        "ORDER BY points DESC LIMIT ?", (limit,)
    )
    return await cur.fetchall()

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
        """INSERT INTO vip_packages(name,price) VALUES(?,?) 
           ON CONFLICT(name) DO UPDATE SET price = excluded.price""",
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
        """INSERT INTO auto_messages(key,value) VALUES(?,?) 
           ON CONFLICT(key) DO UPDATE SET value = excluded.value""",
        (key, value)
    )
    await c.commit()

# ================================================================
# 🔹🔹🔹 الإعلانات التجارية (جديد)
# ================================================================
async def add_commercial_ad(user_id, content_type, content_file_id, content_text,
                           duration, audience, price_stars, price_money,
                           schedule_time=None, repeat_type='once', coupon=None, discount=0):
    """إضافة إعلان تجاري جديد"""
    c = await get_conn()
    cur = await c.execute(
        """INSERT INTO commercial_ads 
           (user_id, content_type, content_file_id, content_text, duration, 
            target_audience, price_stars, price_money, schedule_time, repeat_type,
            coupon_code, discount_percent)
           VALUES(?,?,?,?,?,?,?,?,?,?,?,?)""",
        (user_id, content_type, content_file_id, content_text, duration,
         audience, price_stars, price_money, schedule_time, repeat_type,
         coupon, discount)
    )
    await c.commit()
    return cur.lastrowid

async def get_commercial_ad(ad_id):
    """جلب إعلان تجاري بالـ ID"""
    c = await get_conn()
    cur = await c.execute("SELECT * FROM commercial_ads WHERE id = ?", (ad_id,))
    return await cur.fetchone()

async def get_user_commercial_ads(user_id):
    """جلب كل إعلانات المستخدم التجارية"""
    c = await get_conn()
    cur = await c.execute(
        "SELECT * FROM commercial_ads WHERE user_id = ? ORDER BY created_at DESC",
        (user_id,)
    )
    return await cur.fetchall()

async def update_commercial_ad_status(ad_id, status):
    """تحديث حالة الإعلان التجاري"""
    c = await get_conn()
    await c.execute("UPDATE commercial_ads SET status = ? WHERE id = ?", (status, ad_id))
    await c.commit()

async def increment_ad_views(ad_id):
    """زيادة عدد المشاهدات"""
    c = await get_conn()
    await c.execute("UPDATE commercial_ads SET views = views + 1 WHERE id = ?", (ad_id,))
    await c.commit()

async def get_pending_commercial_ads():
    """جلب الإعلانات التجارية المعلقة"""
    c = await get_conn()
    cur = await c.execute("SELECT * FROM commercial_ads WHERE status = 'pending'")
    return await cur.fetchall()

async def get_active_commercial_ads():
    """جلب الإعلانات التجارية النشطة"""
    c = await get_conn()
    cur = await c.execute("SELECT * FROM commercial_ads WHERE status = 'active'")
    return await cur.fetchall()

# ================================================================
# 🔹🔹🔹 تبادل المتابعين (جديد)
# ================================================================
async def add_exchange_ad(user_id, channel_id, channel_type, channel_size, ad_text, ad_link):
    """إضافة إعلان تبادل جديد"""
    c = await get_conn()
    cur = await c.execute(
        """INSERT INTO exchange_ads 
           (user_id, channel_id, channel_type, channel_size, ad_text, ad_link)
           VALUES(?,?,?,?,?,?)""",
        (user_id, channel_id, channel_type, channel_size, ad_text, ad_link)
    )
    await c.commit()
    return cur.lastrowid

async def get_pending_exchange_ads():
    """جلب إعلانات التبادل المعلقة"""
    c = await get_conn()
    cur = await c.execute("SELECT * FROM exchange_ads WHERE status = 'pending'")
    return await cur.fetchall()

async def get_verified_exchange_ads():
    """جلب إعلانات التبادل الموثقة"""
    c = await get_conn()
    cur = await c.execute("SELECT * FROM exchange_ads WHERE status = 'verified'")
    return await cur.fetchall()

async def update_exchange_ad_status(ad_id, status):
    """تحديث حالة إعلان التبادل"""
    c = await get_conn()
    await c.execute("UPDATE exchange_ads SET status = ? WHERE id = ?", (status, ad_id))
    await c.commit()

async def calculate_exchange_points(channel_size):
    """حساب النقاط حسب حجم القناة"""
    # كل 100 مشترك = 10 نقاط، بحد أدنى 10 نقاط
    return max(10, (channel_size // 100) * 10)

async def get_channel_size(bot, channel_id):
    """جلب عدد المشتركين في القناة"""
    try:
        chat = await bot.get_chat(channel_id)
        return chat.member_count or 0
    except Exception:
        return 0

# ================================================================
# 🔹🔹🔹 التحقق من المنشورات (جديد)
# ================================================================
async def add_verification_post(user_id, channel_id, post_link):
    """تسجيل منشور للتحقق"""
    c = await get_conn()
    cur = await c.execute(
        """INSERT INTO verification_posts (user_id, channel_id, post_link)
           VALUES(?,?,?)""",
        (user_id, channel_id, post_link)
    )
    await c.commit()
    return cur.lastrowid

async def verify_post(post_id):
    """تأكيد التحقق من منشور"""
    c = await get_conn()
    await c.execute(
        "UPDATE verification_posts SET verified = 1, verified_at = CURRENT_TIMESTAMP WHERE id = ?",
        (post_id,)
    )
    await c.commit()

async def get_user_verification(user_id, channel_id):
    """التحقق من أن المستخدم نشر إعلان البوت في قناته"""
    c = await get_conn()
    cur = await c.execute(
        "SELECT * FROM verification_posts WHERE user_id = ? AND channel_id = ? AND verified = 1",
        (user_id, channel_id)
    )
    return await cur.fetchone()

# ================================================================
# 🔹🔹🔹 مجموعات البث (Batch) (جديد)
# ================================================================
async def create_broadcast_batch(scheduled_time, total_ads, total_channels):
    """إنشاء مجموعة بث جديدة"""
    c = await get_conn()
    cur = await c.execute(
        """INSERT INTO broadcast_batches (scheduled_time, total_ads, total_channels)
           VALUES(?,?,?)""",
        (scheduled_time, total_ads, total_channels)
    )
    await c.commit()
    return cur.lastrowid

async def get_pending_batches():
    """جلب مجموعات البث المعلقة"""
    c = await get_conn()
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    cur = await c.execute(
        "SELECT * FROM broadcast_batches WHERE status = 'pending' AND scheduled_time <= ?",
        (now,)
    )
    return await cur.fetchall()

async def update_batch_status(batch_id, status, sent=0, failed=0):
    """تحديث حالة مجموعة البث"""
    c = await get_conn()
    await c.execute(
        "UPDATE broadcast_batches SET status = ?, sent_count = sent_count + ?, failed_count = failed_count + ? WHERE id = ?",
        (status, sent, failed, batch_id)
    )
    await c.commit()

# ================================================================
# 🔹🔹🔹 كوبونات الخصم (جديد)
# ================================================================
async def validate_coupon(code):
    """التحقق من صحة الكوبون"""
    c = await get_conn()
    cur = await c.execute(
        "SELECT * FROM coupons WHERE code = ? AND is_active = 1",
        (code,)
    )
    coupon = await cur.fetchone()
    if not coupon:
        return None, "كوبون غير موجود"
    if coupon['max_uses'] > 0 and coupon['used_count'] >= coupon['max_uses']:
        return None, "الكوبون مستخدم بالكامل"
    if coupon['expires_at'] and coupon['expires_at'] < datetime.now().strftime("%Y-%m-%d"):
        return None, "الكوبون منتهي الصلاحية"
    return coupon, None

async def use_coupon(code):
    """استخدام كوبون (زيادة عداد الاستخدام)"""
    c = await get_conn()
    await c.execute(
        "UPDATE coupons SET used_count = used_count + 1 WHERE code = ?",
        (code,)
    )
    await c.commit()

async def add_coupon(code, discount, max_uses=0, expires_at=None):
    """إضافة كوبون جديد"""
    c = await get_conn()
    await c.execute(
        """INSERT INTO coupons (code, discount_percent, max_uses, expires_at)
           VALUES(?,?,?,?)""",
        (code, discount, max_uses, expires_at)
    )
    await c.commit()

# ================================================================
# 🔹🔹🔹 معلومات المطور (جديد)
# ================================================================
async def get_developer_info(key):
    """جلب معلومة عن المطور"""
    c = await get_conn()
    cur = await c.execute("SELECT value FROM developer_info WHERE key = ?", (key,))
    row = await cur.fetchone()
    return row[0] if row else None

async def set_developer_info(key, value):
    """تحديث معلومة عن المطور"""
    c = await get_conn()
    await c.execute(
        """INSERT INTO developer_info(key,value) VALUES(?,?)
           ON CONFLICT(key) DO UPDATE SET value = excluded.value""",
        (key, value)
    )
    await c.commit()

async def get_commercial_setting(key, default=None):
    """جلب إعداد من إعدادات الإعلانات التجارية"""
    c = await get_conn()
    cur = await c.execute("SELECT value FROM commercial_settings WHERE key = ?", (key,))
    row = await cur.fetchone()
    if row:
        try:
            return int(row[0])
        except:
            return row[0]
    return default

async def set_commercial_setting(key, value):
    """تحديث إعداد من إعدادات الإعلانات التجارية"""
    c = await get_conn()
    await c.execute(
        """INSERT INTO commercial_settings(key,value) VALUES(?,?)
           ON CONFLICT(key) DO UPDATE SET value = excluded.value""",
        (key, str(value))
    )
    await c.commit()
