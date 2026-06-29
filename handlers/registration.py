from aiogram import Router, F
from aiogram.types import Message, ReplyKeyboardRemove
from aiogram.fsm.context import FSMContext
from states.forms import RegistrationForm
from database.crud import create_user, get_user, log_action
from keyboards.reply import phone_keyboard, main_menu, skip_keyboard
from utils.validators import validate_name, validate_phone
from utils.translations import get_text

router = Router()

@router.message(RegistrationForm.first_name)
async def process_first_name(message: Message, state: FSMContext):
    text = message.text.strip() if message.text else ""
    if not validate_name(text):
        await message.answer(get_text("invalid_name", "uz"))
        return
        
    await state.update_data(first_name=text)
    await state.set_state(RegistrationForm.last_name)
    await message.answer(
        get_text("ask_lastname", "uz"),
        reply_markup=skip_keyboard("uz")
    )

@router.message(RegistrationForm.last_name)
async def process_last_name(message: Message, state: FSMContext):
    # If user wants to skip, they write '-'
    text = message.text.strip() if message.text else ""
    if text == "❌ Bekor qilish" or text.lower() == "cancel" or text.lower() == "отмена":
        await state.clear()
        await message.answer("❌ Ro'yxatdan o'tish bekor qilindi. Qayta boshlash uchun /start bosing.", reply_markup=ReplyKeyboardRemove())
        return
        
    last_name = None if text == "-" else text
    await state.update_data(last_name=last_name)
    await state.set_state(RegistrationForm.phone)
    await message.answer(
        get_text("ask_phone", "uz"),
        reply_markup=phone_keyboard("uz")
    )

@router.message(RegistrationForm.phone)
async def process_phone(message: Message, state: FSMContext):
    # Fetch phone number
    if message.contact:
        phone = message.contact.phone_number
    else:
        phone = message.text.strip() if message.text else ""
        if phone == "❌ Bekor qilish" or phone.lower() == "cancel" or phone.lower() == "отмена":
            await state.clear()
            await message.answer("❌ Ro'yxatdan o'tish bekor qilindi. Qayta boshlash uchun /start bosing.", reply_markup=ReplyKeyboardRemove())
            return
            
    norm_phone = validate_phone(phone)
    if not norm_phone:
        await message.answer(get_text("invalid_phone", "uz"))
        return
        
    data = await state.get_data()
    first_name = data["first_name"]
    last_name = data.get("last_name")
    
    full_name = first_name
    if last_name:
        full_name += f" {last_name}"
        
    # Check if this user is hardcoded as admin in settings
    is_admin = 0
    if message.from_user.id in settings_admin_ids():
        is_admin = 1
        
    # Save user to DB
    await create_user(
        tg_id=message.from_user.id,
        username=message.from_user.username,
        full_name=full_name,
        phone=norm_phone,
        language="uz", # default lang is uz
        is_admin=is_admin
    )
    
    await log_action(message.from_user.id, "registered")
    await state.clear()
    
    await message.answer(
        get_text("reg_success", "uz", name=full_name, phone=norm_phone),
        reply_markup=main_menu("uz", is_admin=(is_admin == 1))
    )

def settings_admin_ids() -> list[int]:
    from config import settings
    return settings.ADMIN_IDS
