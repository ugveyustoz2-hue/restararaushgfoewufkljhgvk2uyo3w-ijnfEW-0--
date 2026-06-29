from aiogram import Router, F
from aiogram.types import Message
from database.crud import update_user_language, log_action
from keyboards.reply import language_keyboard, main_menu
from utils.translations import get_text

router = Router()

@router.message(F.text.in_({"⚙️ Sozlamalar", "⚙️ Настройки", "⚙️ Settings"}))
async def show_settings(message: Message, db_user: dict):
    lang = db_user.get("language", "uz")
    await log_action(message.from_user.id, "settings_opened")
    await message.answer(
        get_text("settings_lang_title", lang),
        reply_markup=language_keyboard()
    )

@router.message(F.text.in_({"🇺🇿 O'zbekcha", "🇷🇺 Русский", "🇬🇧 English"}))
async def process_language_change(message: Message, db_user: dict):
    txt = message.text
    new_lang = "uz"
    if "Русский" in txt:
        new_lang = "ru"
    elif "English" in txt:
        new_lang = "en"
        
    await update_user_language(message.from_user.id, new_lang)
    await log_action(message.from_user.id, f"language_changed_to_{new_lang}")
    
    # Reload user information structure
    is_admin = db_user.get("is_admin", 0) == 1
    
    await message.answer(
        get_text("lang_changed", new_lang),
        reply_markup=main_menu(new_lang, is_admin=is_admin)
    )
