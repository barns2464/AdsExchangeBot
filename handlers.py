from aiogram import Bot, types, F
from aiogram.filters import CommandStart, Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, Message, LabeledPrice, PreCheckoutQuery, InlineKeyboardMarkup, InlineKeyboardButton
from config import ADMIN_ID, MAIN_CHANNEL
import keyboards as kb
import database as db
import random

class UserStates(StatesGroup):
    waiting_for_link = State()
    waiting_for_text = State()

# --- التحقق من الاشتراك ---
async def check_sub(bot: Bot, user_id: int) -> bool:
    return True # <--- تم تعطيل التحقق مؤقتاً
    try:
        member = await bot.get_chat_member(chat_id=MAIN_CHANNEL, user_id=user_id)
        if member.status in ["left", "kicked"]: return False
        extra = await db.get_force_channels()
        for ch_id, _ in extra:
            m = await bot.get_chat_member(chat_id=ch_id, user_id=user_id)
            if m.status in ["left", "kicked"]: return False
        return True
    except: return False

# تم حذف @CommandStart() من هنا
async def cmd_start(message: Message, bot: Bot):
    await db.get_user(message.from_user.id)
    if not await check_sub(bot, message.from_user.id):
        await message.answer("⚠️ يرجى الاشتراك في القنوات أولاً للاستخدام:", reply_markup=kb.force_sub_keyboard([]))
        return
    await message.answer("أهلاً بك في بوت النسر 🦅\nاختر من القائمة:", reply_markup=kb.main_menu_keyboard())

# --- إضافة إعلان ---
@F.data == "add_new_ad"
async def cb_add_ad(call: CallbackQuery, state: FSMContext):
    await call.message.answer("أرسل رابط مجموعتك:")
    await state.set_state(UserStates.waiting_for_link)
    await call.answer()

# تم إزالة الفلتر القديم من هنا
async def process_link(message: Message, state: FSMContext):
    if not message.text or not message.text.startswith("https://t.me/"):
        return # تجاهل إذا لم يكن رابطاً
        
    await state.update_data(link=message.text)
    await message.answer("أرسل نص الإعلان:")
    await state.set_state(UserStates.waiting_for_text)

# تم إزالة الفلتر القديم من هنا أيضاً
async def process_text(message: Message, state: FSMContext):
    if await state.get_state() != UserStates.waiting_for_text: return
    data = await state.get_data()
    await db.add_ad(message.from_user.id, data['link'], message.text)
    
    # عرض خيارات الدفع
    markup = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="نشر عادي (انتظار الموافقة)", callback_data="post_free")],
        [InlineKeyboardButton(text="نشر فوري (50 نجمة) ⭐", callback_data="post_vip")]
    ])
    await message.answer("تم استلام إعلانك. اختر طريقة النشر:", reply_markup=markup)
    await state.clear()

# --- الدفع بالنجوم (Telegram Stars) ---
@F.data == "post_vip"
async def cb_pay_stars(call: CallbackQuery, bot: Bot):
    await bot.send_invoice(
        chat_id=call.from_user.id,
        title="نشر إعلان فوري",
        description="سيتم نشر إعلانك في كل المجموعات فوراً دون انتظار.",
        payload="vip_ad_payload",
        provider_token="", 
        currency="XTR", 
        prices=[LabeledPrice(label="نشر VIP", amount=50)]
    )
    await call.answer()

# تم إزالة الفلتر القديم من هنا
async def pre_checkout(pre_checkout_query: PreCheckoutQuery):
    await pre_checkout_query.answer(ok=True)

# تم إزالة الفلتر القديم من هنا
async def successful_payment(message: Message):
    await db.add_balance(message.from_user.id, 100) 
    await message.answer("✅ تم الدفع بنجاح! سيتم نشر إعلانك فوراً وتمت إضافة 100 نقطة لرصيدك.")

# --- الفعاليات والمسابقات ---
@F.data == "join_giveaway"
async def cb_join_giveaway(call: CallbackQuery):
    await db.join_giveaway(1, call.from_user.id) 
    await call.answer("✅ تم تسجيلك في السحب على الجائزة! حظاً موفقاً.", show_alert=True)
