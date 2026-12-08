"""
🦅 بوت النسر - AdsExchangeBot
نظام Plugins: كل ميزة في ملف مستقل
"""

import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from apscheduler.schedulers.asyncio import AsyncIOScheduler

from config import BOT_TOKEN
import database as db
from plugins import load_all_plugins

# إعداد السجلات
logging.basicConfig(level=logging.INFO)

# إنشاء البوت والموزع
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher(storage=MemoryStorage())
scheduler = AsyncIOScheduler(timezone="Asia/Riyadh")

async def main():
    """نقطة البداية"""
    # تهيئة قاعدة البيانات
    await db.init_db()
    
    # ✨ تحميل كل الـ plugins تلقائياً!
    load_all_plugins(dp, bot, scheduler)
    
    # بدء الجدولة
    scheduler.start()
    
    print("✅ بوت النسر يعمل بكامل قوته!")
    print("📊 نظام Plugins: مفعّل")
    print("💾 قاعدة البيانات: متصلة")
    
    # بدء البوت
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
