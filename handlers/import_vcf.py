import io
from aiogram import Router, F
from aiogram.types import Message
from aiogram.filters import Command
from database.crud import add_contact, get_contact_by_phone, add_group, get_groups, log_action
from utils.vcard_parser import parse_vcard_stream
from utils.translations import get_text

router = Router()

@router.message(Command("import"))
async def cmd_import_info(message: Message, db_user: dict):
    lang = db_user.get("language", "uz")
    await message.answer(get_text("import_title", lang))

@router.message(F.document & (F.document.file_name.endswith(".vcf") | F.document.file_name.endswith(".vcard")))
async def process_vcard_upload(message: Message, db_user: dict):
    lang = db_user.get("language", "uz")
    owner_id = message.from_user.id
    
    status_msg = await message.answer(get_text("import_processing", lang))
    
    try:
        # Download document into memory
        file_obj = await message.bot.get_file(message.document.file_id)
        file_buf = io.BytesIO()
        await message.bot.download_file(file_obj.file_path, file_buf)
        
        file_content = file_buf.getvalue().decode("utf-8", errors="ignore")
        
        # Parse contacts
        parsed_contacts = parse_vcard_stream(file_content)
        if not parsed_contacts:
            await status_msg.edit_text(get_text("import_error", lang))
            return
            
        added = 0
        skipped = 0
        
        # Preload user groups to prevent duplicate queries
        user_groups = {g["name"] for g in await get_groups(owner_id)}
        
        for pc in parsed_contacts:
            phone = pc["phone"]
            first_name = pc["first_name"]
            last_name = pc["last_name"]
            email = pc["email"]
            note = pc["note"]
            group_name = pc["group_name"]
            
            # Check duplicate
            dup = await get_contact_by_phone(owner_id, phone)
            if dup:
                skipped += 1
                continue
                
            # Check group
            if group_name not in user_groups:
                await add_group(owner_id, group_name, "Avtomatik import")
                user_groups.add(group_name)
                
            # Add to database
            await add_contact(
                owner_id=owner_id,
                first_name=first_name,
                last_name=last_name,
                phone=phone,
                email=email,
                note=note,
                group_name=group_name
            )
            added += 1
            
        await log_action(owner_id, f"imported_vcard_contacts:{added}")
        await status_msg.edit_text(
            get_text("import_success", lang, added=added, skipped=skipped)
        )
        
    except Exception as e:
        await status_msg.edit_text(get_text("import_error", lang) + f"\n[Dev Info: {str(e)}]")
