from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, BufferedInputFile
from aiogram.filters import Command
from database.crud import get_contacts, get_contact_count, log_action
from keyboards.inline import export_options_keyboard
from utils.export_csv import export_contacts_csv, export_contacts_xlsx, export_contacts_vcard
from utils.translations import get_text

router = Router()

@router.message(Command("export"))
async def cmd_export_start(message: Message, db_user: dict):
    lang = db_user.get("language", "uz")
    await log_action(message.from_user.id, "export_initiated")
    await message.answer(
        get_text("export_title", lang),
        reply_markup=export_options_keyboard(lang)
    )

@router.callback_query(F.data.startswith("export:"))
async def process_export_callback(call: CallbackQuery, db_user: dict):
    lang = db_user.get("language", "uz")
    fmt = call.data.split(":")[1]
    tg_id = call.from_user.id
    
    count = await get_contact_count(tg_id)
    if count == 0:
        await call.answer(get_text("contacts_empty", lang), show_alert=True)
        return
        
    await call.answer("⏳ Fayl tayyorlanmoqda...", show_alert=False)
    
    # Load all contacts
    contacts = await get_contacts(tg_id, page=1, per_page=10000)
    
    if fmt == "csv":
        file_bytes = export_contacts_csv(contacts)
        filename = "contacts.csv"
    elif fmt == "excel":
        file_bytes = export_contacts_xlsx(contacts)
        filename = "contacts.xlsx"
    else: # vcard
        file_bytes = export_contacts_vcard(contacts)
        filename = "contacts.vcf"
        
    input_file = BufferedInputFile(file_bytes.getvalue(), filename=filename)
    
    await log_action(tg_id, f"contacts_exported_{fmt}")
    
    # Send document
    await call.message.answer_document(
        document=input_file,
        caption=f"📋 Jami kontaktlar: {count} ({fmt.upper()})"
    )
    # Delete original inline menu
    await call.message.delete()
