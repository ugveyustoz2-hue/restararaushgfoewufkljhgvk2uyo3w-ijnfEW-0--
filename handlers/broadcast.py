import asyncio
import logging
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, ReplyKeyboardRemove
from aiogram.fsm.context import FSMContext
from aiogram.filters import Command
from states.forms import BroadcastForm
from database.crud import get_all_users, add_broadcast, log_action
from keyboards.reply import confirm_keyboard, main_menu
from config import settings

router = Router()
logger = logging.getLogger(__name__)

def is_admin_check(db_user: dict | None, user_id: int) -> bool:
    if db_user and db_user.get("is_admin") == 1:
        return True
    if user_id in settings.ADMIN_IDS:
        return True
    return False

# --- START BROADCAST FLOW ---

@router.message(Command("broadcast"))
async def start_broadcast_command(message: Message, state: FSMContext, db_user: dict | None):
    if not is_admin_check(db_user, message.from_user.id):
        await message.answer("❌ Ruxsat yo'q.")
        return
        
    await state.set_state(BroadcastForm.message)
    lang = db_user.get("language", "uz") if db_user else "uz"
    
    cancel_text = "Bekor qilish uchun istalgan bekor so'zini yozing."
    await message.answer(
        "📢 **Tarqatiladigan xabar matnini yuboring:**\n\n"
        "(Rasm, havola yoki formatlashlardan foydalanishingiz mumkin)",
        reply_markup=ReplyKeyboardRemove()
    )

@router.callback_query(F.data == "admin_broadcast")
async def start_broadcast_callback(call: CallbackQuery, state: FSMContext, db_user: dict | None):
    if not is_admin_check(db_user, call.from_user.id):
        await call.answer("❌ Ruxsat yo'q", show_alert=True)
        return
        
    await state.set_state(BroadcastForm.message)
    await call.message.answer(
        "📢 **Tarqatiladigan xabar matnini yuboring:**",
        reply_markup=ReplyKeyboardRemove()
    )
    await call.answer()

# --- MESSAGE CONTENT CAPTURE ---

@router.message(BroadcastForm.message)
async def process_broadcast_message(message: Message, state: FSMContext, db_user: dict | None):
    # Store copy of the message (we can copy_to users later)
    # This keeps formatting, buttons, media intact!
    # aiogram's send_copy is extremely convenient for this!
    lang = db_user.get("language", "uz") if db_user else "uz"
    is_admin = is_admin_check(db_user, message.from_user.id)
    
    # Simple cancel check
    if message.text and message.text.strip().lower() in ["cancel", "bekor qilish", "отмена"]:
        await state.clear()
        await message.answer("❌ E'lon bekor qilindi.", reply_markup=main_menu(lang, is_admin))
        return
        
    await state.update_data(broadcast_msg_id=message.message_id, broadcast_chat_id=message.chat.id)
    await state.set_state(BroadcastForm.confirm)
    
    await message.answer("👇 **Xabar quyidagi ko'rinishda yuboriladi:**")
    await message.copy_to(chat_id=message.chat.id)
    
    await message.answer(
        "❓ **Ushbu xabarni barcha foydalanuvchilarga yuborishni tasdiqlaysizmi?**",
        reply_markup=confirm_keyboard(lang)
    )

# --- CONFIRMATION AND EXECUTION ---

@router.message(BroadcastForm.confirm)
async def process_broadcast_confirm(message: Message, state: FSMContext, db_user: dict | None):
    lang = db_user.get("language", "uz") if db_user else "uz"
    is_admin = is_admin_check(db_user, message.from_user.id)
    txt = message.text.strip().lower() if message.text else ""
    
    yes_variants = ["ha", "да", "yes", "tasdiqlayman"]
    
    if txt not in yes_variants:
        await state.clear()
        await message.answer("❌ E'lon yuborish bekor qilindi.", reply_markup=main_menu(lang, is_admin))
        return
        
    data = await state.get_data()
    msg_id = data["broadcast_msg_id"]
    from_chat_id = data["broadcast_chat_id"]
    
    await message.answer("⏳ Tarqatish boshlandi. Iltimos kuting...", reply_markup=ReplyKeyboardRemove())
    
    # Get active users
    users = await get_all_users(include_blocked=False)
    
    sent_count = 0
    fail_count = 0
    
    for u in users:
        target_id = u["tg_id"]
        # Skip sending to self (optional, let's send to see feedback)
        try:
            await message.bot.copy_message(
                chat_id=target_id,
                from_chat_id=from_chat_id,
                message_id=msg_id
            )
            sent_count += 1
        except Exception as e:
            logger.warning(f"Could not broadcast message to user {target_id}: {e}")
            fail_count += 1
            
        # Standard anti-flood throttling sleep
        await asyncio.sleep(0.05)
        
    # Log broadcast to DB
    await add_broadcast(
        admin_id=message.from_user.id,
        message=f"[Copy of Message ID: {msg_id}]",
        sent_count=sent_count,
        fail_count=fail_count
    )
    
    await log_action(message.from_user.id, f"broadcast_completed_sent:{sent_count}")
    await state.clear()
    
    report_text = (
        "✅ **Tarqatish yakunlandi!**\n\n"
        f"🟢 Muvaffaqiyatli yuborildi: {sent_count} ta\n"
        f"🔴 Yuborib bo'lmadi (bloklaganlar): {fail_count} ta"
    )
    await message.answer(report_text, reply_markup=main_menu(lang, is_admin))
