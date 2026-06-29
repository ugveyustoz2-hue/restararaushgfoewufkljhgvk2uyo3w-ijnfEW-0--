from aiogram import Router, F
from aiogram.types import Message
from aiogram.filters import CommandStart, Command
from aiogram.fsm.context import FSMContext
from states.forms import RegistrationForm
from keyboards.reply import main_menu
from utils.translations import get_text
from database.crud import log_action

router = Router()

@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext, db_user: dict | None):
    await state.clear()
    
    if db_user:
        lang = db_user.get("language", "uz")
        is_admin = db_user.get("is_admin", 0) == 1
        name = db_user.get("full_name", message.from_user.full_name)
        
        await log_action(message.from_user.id, "start_registered")
        await message.answer(
            get_text("welcome_registered", lang, name=name),
            reply_markup=main_menu(lang, is_admin=is_admin)
        )
    else:
        # Start registration state machine
        await state.set_state(RegistrationForm.first_name)
        await message.answer(
            get_text("start_registration", "uz")
        )

@router.message(Command("help"))
async def cmd_help(message: Message, db_user: dict | None):
    lang = db_user.get("language", "uz") if db_user else "uz"
    
    if lang == "uz":
        help_text = (
            "🇺🇿 **Yordam bo'limi**\n\n"
            "Ushbu bot orqali siz shaxsiy kontaktlaringizni xavfsiz va qulay saqlashingiz mumkin.\n"
            "Imkoniyatlar:\n"
            "- Kontaktlarni guruhlarga ajratish\n"
            "- Sevimlilarga qo'shish (⭐)\n"
            "- Eslatmalar tayinlash (⏰)\n"
            "- Kontaktlarni CSV/Excel/vCard formatlarida eksport qilish\n"
            "- vCard fayllaridan kontaktlarni import qilish\n\n"
            "Buyruqlar:\n"
            "/start - Botni ishga tushirish\n"
            "/help - Yordam matnini ko'rish"
        )
    elif lang == "ru":
        help_text = (
            "🇷🇺 **Раздел помощи**\n\n"
            "С помощью этого бота вы можете безопасно и удобно хранить свои контакты.\n"
            "Возможности:\n"
            "- Группировка контактов\n"
            "- Добавление в избранное (⭐)\n"
            "- Установка напоминаний (⏰)\n"
            "- Экспорт контактов в форматы CSV/Excel/vCard\n"
            "- Импорт контактов из файлов vCard (.vcf)\n\n"
            "Команды:\n"
            "/start - Запуск бота\n"
            "/help - Показать помощь"
        )
    else:
        help_text = (
            "🇬🇧 **Help Section**\n\n"
            "With this bot, you can manage and store your personal contacts securely.\n"
            "Features:\n"
            "- Group contacts into categories\n"
            "- Add contacts to favorites (⭐)\n"
            "- Schedule reminders for contacts (⏰)\n"
            "- Export contacts to CSV/Excel/vCard sheets\n"
            "- Import contacts from uploaded vCard (.vcf) files\n\n"
            "Commands:\n"
            "/start - Start the bot\n"
            "/help - View this help menu"
        )
    
    await log_action(message.from_user.id, "help")
    await message.answer(help_text, parse_mode="Markdown")
