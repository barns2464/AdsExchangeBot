import random
from aiogram import Bot, types
import database as db

# ✅ تم حذف: from database import DB_NAME
# ✅ تم حذف: import aiosqlite
# الآن كل شيء عبر دوال database

AZKAR_LIST = [
    "🌿 سبحان الله وبحمده، سبحان الله العظيم.",
    "🌿 اللهم صلِّ وسلم على نبينا محمد.",
    "🌿 لا إله إلا الله وحده لا شريك له، له الملك وله الحمد وهو على كل شيء قدير.",
    "🌿 أستغفر الله العظيم وأتوب إليه."
]

async def welcome_new_member(message: types.Message, bot: Bot):
    """ترحيب بالعضو الجديد + ميزة الحماية"""
    if not message.new_chat_members:
        return
    
    chat_id = message.chat.id
    
    # ✅ استخدام دالة database بدلاً من الاتصال المباشر
    settings = await db.get_group_settings(chat_id)
    
    if not settings:
        return
    
    welcome_text, is_protected = settings
    
    for member in message.new_chat_members:
        if member.is_bot:
            continue
        
        # ميزة الحماية (Captcha) - تقييد العضو حتى يتحقق
        if is_protected == 1:
            try:
                await bot.restrict_chat_member(
                    chat_id, member.id,
                    types.ChatPermissions(can_send_messages=False)
                )
                # هنا يمكن إضافة كود لإرسال زر التحقق وإلغاء الكتم
            except Exception:
                pass
        
        # إرسال رسالة الترحيب
        final_text = welcome_text.replace("{name}", member.first_name or "عضو جديد")
        final_text = final_text.replace("{group}", message.chat.title or "المجموعة")
        
        try:
            await message.answer(final_text)
        except Exception:
            pass

async def send_daily_azkar(bot: Bot, chat_id: int):
    """إرسال ذكر عشوائي يومياً"""
    zikr = random.choice(AZKAR_LIST)
    try:
        await bot.send_message(
            chat_id,
            f"📿 **ذكر اليوم:**\n\n{zikr}",
            parse_mode="Markdown"
        )
    except Exception:
        pass
