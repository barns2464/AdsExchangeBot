import aiosqlite
from datetime import datetime

DB_NAME = "ads_bot.db"

async def init_db():
    async with aiosqlite.connect(DB_NAME) as db:
        # جدول المستخدمين (للاقتصاد والاشتراكات المدفوعة)
        await db.execute("""CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            balance INTEGER DEFAULT 0,
            is_vip INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )""")
        
        # جدول المجموعات
        await db.execute("""CREATE TABLE IF NOT EXISTS groups (
            chat_id INTEGER PRIMARY KEY,
            title TEXT,
            owner_id INTEGER,
            status INTEGER DEFAULT 0, 
            welcome_text TEXT DEFAULT 'أهلاً بك {name} في {group}!',
            is_protected INTEGER DEFAULT 0,
            is_vip INTEGER DEFAULT 0
        )""")
        
        # جدول الإعلانات
        await db.execute("""CREATE TABLE IF NOT EXISTS ads (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            group_link TEXT,
            text TEXT,
            status INTEGER DEFAULT 0,
            publish_time TEXT DEFAULT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )""")
        
        # جدول الفعاليات والجوائز
        await db.execute("""CREATE TABLE IF NOT EXISTS giveaways (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT,
            prize TEXT,
            is_active INTEGER DEFAULT 1
        )""")
        
        # جدول المشاركين في الفعاليات
        await db.execute("""CREATE TABLE IF NOT EXISTS giveaway_participants (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            giveaway_id INTEGER,
            user_id INTEGER
        )""")
        
        # جدول قنوات الاشتراك الإجباري
        await db.execute("""CREATE TABLE IF NOT EXISTS force_channels (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            channel_id TEXT,
            channel_link TEXT
        )""")
        
        await db.commit()

# --- دوال المستخدمين والاقتصاد ---
async def get_user(user_id):
    async with aiosqlite.connect(DB_NAME) as db:
        async with db.execute("SELECT balance, is_vip FROM users WHERE user_id = ?", (user_id,)) as cursor:
            res = await cursor.fetchone()
            if not res:
                await db.execute("INSERT INTO users (user_id) VALUES (?)", (user_id,))
                await db.commit()
                return 0, 0
            return res

async def add_balance(user_id, amount):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("UPDATE users SET balance = balance + ? WHERE user_id = ?", (amount, user_id))
        await db.commit()

# --- دوال المجموعات ---
async def add_group(chat_id, title, owner_id):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("INSERT OR IGNORE INTO groups (chat_id, title, owner_id) VALUES (?, ?, ?)", (chat_id, title, owner_id))
        await db.commit()

async def get_pending_groups():
    async with aiosqlite.connect(DB_NAME) as db:
        async with db.execute("SELECT chat_id, title FROM groups WHERE status = 0") as cursor:
            return await cursor.fetchall()

async def update_group_status(chat_id, status):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("UPDATE groups SET status = ? WHERE chat_id = ?", (status, chat_id))
        await db.commit()

# --- دوال الإعلانات ---
async def add_ad(user_id, link, text):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("INSERT INTO ads (user_id, group_link, text) VALUES (?, ?, ?)", (user_id, link, text))
        await db.commit()

async def get_pending_ads():
    async with aiosqlite.connect(DB_NAME) as db:
        async with db.execute("SELECT id, group_link, text FROM ads WHERE status = 0") as cursor:
            return await cursor.fetchall()

async def approve_ad(ad_id, time):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("UPDATE ads SET status = 1, publish_time = ? WHERE id = ?", (time, ad_id))
        await db.commit()

# --- دوال الفعاليات ---
async def create_giveaway(title, prize):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("INSERT INTO giveaways (title, prize) VALUES (?, ?)", (title, prize))
        await db.commit()

async def join_giveaway(giveaway_id, user_id):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("INSERT INTO giveaway_participants (giveaway_id, user_id) VALUES (?, ?)", (giveaway_id, user_id))
        await db.commit()

async def get_giveaway_participants(giveaway_id):
    async with aiosqlite.connect(DB_NAME) as db:
        async with db.execute("SELECT user_id FROM giveaway_participants WHERE giveaway_id = ?", (giveaway_id,)) as cursor:
            return await cursor.fetchall()

# --- دوال قنوات الاشتراك ---
async def get_force_channels():
    async with aiosqlite.connect(DB_NAME) as db:
        async with db.execute("SELECT channel_id, channel_link FROM force_channels") as cursor:
            return await cursor.fetchall()