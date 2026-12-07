import random
import aiosqlite
from aiogram import Bot, types
from database import DB_NAME

AZKAR_LIST = [
    "🌿 سبحان الله وبحمده، سبحان الله العظيم.",
    "🌿 اللهم صلِّ وسلم على نبينا محمد.",
    "🌿 لا إله إلا الله وحده لا شريك له، له الملك وله الحمد وهو على كل شيء قدير.",
    "🌿 أستغفر الله العظيم وأتوب إليه."
]

async def welcome_new_member(message: types.Message, bot: Bot):
    if not message.new_chat_members:
        return
    chat_id = message.chat.id
    async with aiosqlite.connect(DB_NAME) as db:
        async with db.execute("SELECT welcome_text, is_protected FROM groups WHERE chat_id = ?", (chat_id,)) as cursor:
            settings = await cursor.fetchone()
    
    if not settings:
        return
        
    welcome_text, is_protected = settings
    for member in message.new_chat_members:
        if member.is_bot: continue
        
        # ميزة الحماية (Captcha)
        if is_protected == 1:
            await bot.restrict_chat_member(chat_id, member.id, can_send_messages=False)
            # هنا يمكن إضافة كود لإرسال زر التحقق وإلغاء الكتم عند الضغط
            
        final_text = welcome_text.replace("{name}", member.first_name).replace("{group}", message.chat.title)
        await message.answer(final_text)

async def send_daily_azkar(bot: Bot, chat_id: int):
    zikr = random.choice(AZKAR_LIST)
    try:
        await bot.send_message(chat_id, f"📿 **ذكر اليوم:**\n\n{zikr}", parse_mode="Markdown")
    except Exception:
        pass