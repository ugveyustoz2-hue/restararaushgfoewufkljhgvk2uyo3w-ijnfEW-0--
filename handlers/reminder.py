from datetime import datetime
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from states.forms import ReminderForm
from database.crud import add_reminder, get_contact_by_id, log_action
from keyboards.reply import main_menu, cancel_keyboard
from utils.translations import get_text

router = Router()

@router.callback_query(F.data.startswith("set_reminder:"))
async def process_set_reminder_start(call: CallbackQuery, state: FSMContext, db_user: dict):
    lang = db_user.get("language", "uz")
    parts = call.data.split(":")
    contact_id = int(parts[1])
    page = int(parts[2])
    
    # Verify contact exists
    c = await get_contact_by_id(contact_id, call.from_user.id)
    if not c:
        await call.answer("❌ Kontakt topilmadi.", show_alert=True)
        return
        
    await state.update_data(rem_contact_id=contact_id, rem_page=page)
    await state.set_state(ReminderForm.date_time)
    
    await call.message.answer(
        get_text("reminder_ask_time", lang),
        reply_markup=cancel_keyboard(lang)
    )
    await call.answer()

@router.message(ReminderForm.date_time)
async def process_reminder_time(message: Message, state: FSMContext, db_user: dict):
    lang = db_user.get("language", "uz")
    text = message.text.strip() if message.text else ""
    is_admin = db_user.get("is_admin", 0) == 1
    
    # Cancel check
    cancel_texts = ["❌ bekor qilish", "❌ cancel", "❌ отмена"]
    if text.lower() in cancel_texts:
        await state.clear()
        await message.answer("❌ Bekor qilindi.", reply_markup=main_menu(lang, is_admin))
        return
        
    # Attempt to parse
    try:
        parsed_dt = datetime.strptime(text, "%Y-%m-%d %H:%M")
        # Check if in future
        if parsed_dt <= datetime.now():
            await message.answer(get_text("reminder_invalid_time", lang))
            return
    except Exception:
        await message.answer(get_text("reminder_invalid_time", lang))
        return
        
    # Save formatted string
    time_str = parsed_dt.strftime("%Y-%m-%d %H:%M:%S")
    await state.update_data(rem_time=time_str)
    
    await state.set_state(ReminderForm.message)
    await message.answer(
        get_text("reminder_ask_msg", lang),
        reply_markup=cancel_keyboard(lang)
    )

@router.message(ReminderForm.message)
async def process_reminder_message(message: Message, state: FSMContext, db_user: dict):
    lang = db_user.get("language", "uz")
    msg_txt = message.text.strip() if message.text else ""
    is_admin = db_user.get("is_admin", 0) == 1
    
    cancel_texts = ["❌ bekor qilish", "❌ cancel", "❌ отмена"]
    if msg_txt.lower() in cancel_texts:
        await state.clear()
        await message.answer("❌ Bekor qilindi.", reply_markup=main_menu(lang, is_admin))
        return
        
    data = await state.get_data()
    contact_id = data["rem_contact_id"]
    time_str = data["rem_time"]
    page = data["rem_page"]
    
    # Store reminder in DB
    await add_reminder(
        owner_id=message.from_user.id,
        contact_id=contact_id,
        reminder_time=time_str,
        message=msg_txt
    )
    
    await log_action(message.from_user.id, "reminder_set")
    await state.clear()
    
    # Render datetime nicely for response
    formatted_time = time_str[:-3] # Remove seconds
    await message.answer(
        get_text("reminder_success", lang, time=formatted_time),
        reply_markup=main_menu(lang, is_admin)
    )
