from aiogram.types import ReplyKeyboardMarkup, KeyboardButton
from aiogram.utils.keyboard import ReplyKeyboardBuilder
from utils.translations import get_text

def phone_keyboard(lang: str = "uz") -> ReplyKeyboardMarkup:
    builder = ReplyKeyboardBuilder()
    text = get_text("share_phone_btn", lang)
    builder.add(KeyboardButton(text=text, request_contact=True))
    return builder.as_markup(resize_keyboard=True, one_time_keyboard=True)

def main_menu(lang: str = "uz", is_admin: bool = False) -> ReplyKeyboardMarkup:
    builder = ReplyKeyboardBuilder()
    builder.add(
        KeyboardButton(text=get_text("menu_contacts", lang)),
        KeyboardButton(text=get_text("menu_add_contact", lang))
    )
    builder.add(
        KeyboardButton(text=get_text("menu_search", lang)),
        KeyboardButton(text=get_text("menu_groups", lang))
    )
    builder.add(
        KeyboardButton(text=get_text("menu_profile", lang)),
        KeyboardButton(text=get_text("menu_settings", lang))
    )
    
    if is_admin:
        builder.row(KeyboardButton(text="🛠️ Admin Panel"))
        
    return builder.as_markup(resize_keyboard=True)

def language_keyboard() -> ReplyKeyboardMarkup:
    builder = ReplyKeyboardBuilder()
    builder.add(
        KeyboardButton(text="🇺🇿 O'zbekcha"),
        KeyboardButton(text="🇷🇺 Русский"),
        KeyboardButton(text="🇬🇧 English")
    )
    builder.adjust(3)
    return builder.as_markup(resize_keyboard=True)

def cancel_keyboard(lang: str = "uz") -> ReplyKeyboardMarkup:
    builder = ReplyKeyboardBuilder()
    cancel_text = "❌ Bekor qilish" if lang == "uz" else "❌ Отмена" if lang == "ru" else "❌ Cancel"
    builder.add(KeyboardButton(text=cancel_text))
    return builder.as_markup(resize_keyboard=True)

def skip_keyboard(lang: str = "uz") -> ReplyKeyboardMarkup:
    builder = ReplyKeyboardBuilder()
    skip_text = "-"
    cancel_text = "❌ Bekor qilish" if lang == "uz" else "❌ Отмена" if lang == "ru" else "❌ Cancel"
    builder.add(KeyboardButton(text=skip_text))
    builder.add(KeyboardButton(text=cancel_text))
    return builder.as_markup(resize_keyboard=True)

def confirm_keyboard(lang: str = "uz") -> ReplyKeyboardMarkup:
    builder = ReplyKeyboardBuilder()
    yes_text = get_text("btn_yes", lang)
    no_text = get_text("btn_no", lang)
    builder.add(KeyboardButton(text=yes_text), KeyboardButton(text=no_text))
    return builder.as_markup(resize_keyboard=True, one_time_keyboard=True)
