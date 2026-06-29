from aiogram import Router, F
from aiogram.types import Message
from database.crud import get_contact_count, log_action
from utils.translations import get_text

router = Router()

@router.message(F.text.in_({"👤 Mening profilim", "👤 Мой профиль", "👤 My Profile"}))
async def show_profile(message: Message, db_user: dict):
    lang = db_user.get("language", "uz")
    tg_id = message.from_user.id
    
    # Get total contacts count
    contact_count = await get_contact_count(tg_id)
    
    # Format language name
    lang_name = "O'zbekcha" if lang == "uz" else "Русский" if lang == "ru" else "English"
    
    # Format registration date
    joined_date = db_user.get("created_at", "N/A")
    
    profile_msg = get_text(
        "profile_title",
        lang,
        tg_id=tg_id,
        name=db_user.get("full_name", message.from_user.full_name),
        phone=db_user.get("phone", "N/A"),
        lang=lang_name,
        contact_count=contact_count,
        joined=joined_date
    )
    
    await log_action(tg_id, "profile_viewed")
    await message.answer(profile_msg, parse_mode="Markdown")
