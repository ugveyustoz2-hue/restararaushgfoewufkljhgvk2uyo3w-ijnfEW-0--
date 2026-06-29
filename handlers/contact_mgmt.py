import math
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, ReplyKeyboardRemove
from aiogram.fsm.context import FSMContext
from states.forms import AddContactForm, EditContactForm, SearchForm
from database.crud import (
    add_contact, get_contacts, get_contact_count, get_contact_by_id,
    get_contact_by_phone, update_contact, delete_contact, get_groups, add_group, log_action
)
from keyboards.inline import (
    contact_list_keyboard, contact_details_keyboard, contact_edit_fields_keyboard,
    contact_delete_confirm_keyboard, group_select_keyboard
)
from keyboards.reply import main_menu, cancel_keyboard, skip_keyboard
from utils.translations import get_text
from utils.validators import validate_name, validate_phone, validate_email

router = Router()
PER_PAGE = 10

# --- LIST CONTACTS ---

@router.message(F.text.in_({"📋 Kontaktlarim", "📋 Мои контакты", "📋 My Contacts"}))
async def list_contacts_message(message: Message, db_user: dict):
    lang = db_user.get("language", "uz")
    tg_id = message.from_user.id
    
    total_contacts = await get_contact_count(tg_id)
    if total_contacts == 0:
        await message.answer(get_text("contacts_empty", lang))
        return
        
    total_pages = math.ceil(total_contacts / PER_PAGE)
    contacts = await get_contacts(tg_id, page=1, per_page=PER_PAGE)
    
    await log_action(tg_id, "contacts_listed")
    await message.answer(
        get_text("contacts_title", lang, page=1, total_pages=total_pages),
        reply_markup=contact_list_keyboard(contacts, page=1, total_pages=total_pages, lang=lang)
    )

@router.callback_query(F.data.startswith("page:"))
async def list_contacts_callback(call: CallbackQuery, db_user: dict):
    lang = db_user.get("language", "uz")
    tg_id = call.from_user.id
    page = int(call.data.split(":")[1])
    
    total_contacts = await get_contact_count(tg_id)
    if total_contacts == 0:
        await call.message.edit_text(get_text("contacts_empty", lang))
        await call.answer()
        return
        
    total_pages = math.ceil(total_contacts / PER_PAGE)
    # Clamp page
    if page < 1:
        page = 1
    if page > total_pages:
        page = total_pages
        
    contacts = await get_contacts(tg_id, page=page, per_page=PER_PAGE)
    
    await call.message.edit_text(
        get_text("contacts_title", lang, page=page, total_pages=total_pages),
        reply_markup=contact_list_keyboard(contacts, page=page, total_pages=total_pages, lang=lang)
    )
    await call.answer()

@router.callback_query(F.data == "close_menu")
async def close_menu_callback(call: CallbackQuery):
    await call.message.delete()
    await call.answer()

@router.callback_query(F.data == "ignore")
async def ignore_callback(call: CallbackQuery):
    await call.answer()

# --- VIEW CONTACT DETAILS ---

@router.callback_query(F.data.startswith("view_contact:"))
async def view_contact_details(call: CallbackQuery, db_user: dict):
    lang = db_user.get("language", "uz")
    parts = call.data.split(":")
    contact_id = int(parts[1])
    page = int(parts[2])
    
    c = await get_contact_by_id(contact_id, call.from_user.id)
    if not c:
        await call.answer("❌ Kontakt topilmadi.", show_alert=True)
        return
        
    is_fav = c["is_favorite"] == 1
    fav_star = "⭐" if is_fav else "❌"
    
    text = get_text(
        "contact_details",
        lang,
        first_name=c["first_name"],
        last_name=c["last_name"] or "-",
        phone=c["phone"],
        email=c["email"] or "-",
        note=c["note"] or "-",
        group_name=c["group_name"],
        favorite_star=fav_star,
        created_at=c["created_at"]
    )
    
    await call.message.edit_text(
        text,
        reply_markup=contact_details_keyboard(contact_id, page, is_fav, lang)
    )
    await call.answer()

# --- TOGGLE FAVORITE ---

@router.callback_query(F.data.startswith("fav_toggle:"))
async def toggle_favorite_callback(call: CallbackQuery, db_user: dict):
    lang = db_user.get("language", "uz")
    parts = call.data.split(":")
    contact_id = int(parts[1])
    page = int(parts[2])
    
    c = await get_contact_by_id(contact_id, call.from_user.id)
    if not c:
        await call.answer("❌ Kontakt topilmadi.", show_alert=True)
        return
        
    new_fav = 1 if c["is_favorite"] == 0 else 0
    await update_contact(contact_id, call.from_user.id, is_favorite=new_fav)
    
    alert_msg = "⭐ Sevimlilarga qo'shildi." if new_fav == 1 else "❌ Sevimlilardan o'chirildi."
    await call.answer(alert_msg)
    
    # Reload view details
    c["is_favorite"] = new_fav
    fav_star = "⭐" if new_fav == 1 else "❌"
    
    text = get_text(
        "contact_details",
        lang,
        first_name=c["first_name"],
        last_name=c["last_name"] or "-",
        phone=c["phone"],
        email=c["email"] or "-",
        note=c["note"] or "-",
        group_name=c["group_name"],
        favorite_star=fav_star,
        created_at=c["created_at"]
    )
    
    await call.message.edit_text(
        text,
        reply_markup=contact_details_keyboard(contact_id, page, new_fav == 1, lang)
    )

# --- ADD CONTACT FSM ---

@router.message(F.text.in_({"➕ Kontakt qo'shish", "➕ Добавить контакт", "➕ Add Contact"}))
async def start_add_contact(message: Message, state: FSMContext, db_user: dict):
    lang = db_user.get("language", "uz")
    await state.set_state(AddContactForm.first_name)
    await message.answer(
        get_text("add_contact_name", lang),
        reply_markup=cancel_keyboard(lang)
    )

@router.message(AddContactForm.first_name)
async def add_contact_first_name(message: Message, state: FSMContext, db_user: dict):
    lang = db_user.get("language", "uz")
    name = message.text.strip() if message.text else ""
    is_admin = db_user.get("is_admin", 0) == 1
    
    # Check cancel
    cancel_texts = ["❌ bekor qilish", "❌ cancel", "❌ отмена"]
    if name.lower() in cancel_texts:
        await state.clear()
        await message.answer("❌ Bekor qilindi.", reply_markup=main_menu(lang, is_admin))
        return
        
    if not validate_name(name):
        await message.answer(get_text("invalid_name", lang))
        return
        
    await state.update_data(first_name=name)
    await state.set_state(AddContactForm.last_name)
    await message.answer(
        get_text("add_contact_lastname", lang),
        reply_markup=skip_keyboard(lang)
    )

@router.message(AddContactForm.last_name)
async def add_contact_last_name(message: Message, state: FSMContext, db_user: dict):
    lang = db_user.get("language", "uz")
    text = message.text.strip() if message.text else ""
    is_admin = db_user.get("is_admin", 0) == 1
    
    cancel_texts = ["❌ bekor qilish", "❌ cancel", "❌ отмена"]
    if text.lower() in cancel_texts:
        await state.clear()
        await message.answer("❌ Bekor qilindi.", reply_markup=main_menu(lang, is_admin))
        return
        
    last_name = None if text == "-" else text
    await state.update_data(last_name=last_name)
    await state.set_state(AddContactForm.phone)
    await message.answer(
        get_text("add_contact_phone", lang),
        reply_markup=cancel_keyboard(lang)
    )

@router.message(AddContactForm.phone)
async def add_contact_phone(message: Message, state: FSMContext, db_user: dict):
    lang = db_user.get("language", "uz")
    text = message.text.strip() if message.text else ""
    is_admin = db_user.get("is_admin", 0) == 1
    
    cancel_texts = ["❌ bekor qilish", "❌ cancel", "❌ отмена"]
    if text.lower() in cancel_texts:
        await state.clear()
        await message.answer("❌ Bekor qilindi.", reply_markup=main_menu(lang, is_admin))
        return
        
    norm_phone = validate_phone(text)
    if not norm_phone:
        await message.answer(get_text("invalid_phone", lang))
        return
        
    # Check duplicate contact
    dup = await get_contact_by_phone(message.from_user.id, norm_phone)
    warning_text = ""
    if dup:
        warning_text = get_text("add_contact_duplicate", lang) + "\n\n"
        # We let the user know, but proceed to email to keep flow simple
        await message.answer(f"⚠️ {get_text('add_contact_duplicate', lang)}")
        
    await state.update_data(phone=norm_phone)
    await state.set_state(AddContactForm.email)
    await message.answer(
        get_text("add_contact_email", lang),
        reply_markup=skip_keyboard(lang)
    )

@router.message(AddContactForm.email)
async def add_contact_email(message: Message, state: FSMContext, db_user: dict):
    lang = db_user.get("language", "uz")
    text = message.text.strip() if message.text else ""
    is_admin = db_user.get("is_admin", 0) == 1
    
    cancel_texts = ["❌ bekor qilish", "❌ cancel", "❌ отмена"]
    if text.lower() in cancel_texts:
        await state.clear()
        await message.answer("❌ Bekor qilindi.", reply_markup=main_menu(lang, is_admin))
        return
        
    if text != "-" and not validate_email(text):
        await message.answer(get_text("add_contact_invalid_email", lang))
        return
        
    email = None if text == "-" else text
    await state.update_data(email=email)
    await state.set_state(AddContactForm.note)
    await message.answer(
        get_text("add_contact_note", lang),
        reply_markup=skip_keyboard(lang)
    )

@router.message(AddContactForm.note)
async def add_contact_note(message: Message, state: FSMContext, db_user: dict):
    lang = db_user.get("language", "uz")
    text = message.text.strip() if message.text else ""
    is_admin = db_user.get("is_admin", 0) == 1
    
    cancel_texts = ["❌ bekor qilish", "❌ cancel", "❌ отмена"]
    if text.lower() in cancel_texts:
        await state.clear()
        await message.answer("❌ Bekor qilindi.", reply_markup=main_menu(lang, is_admin))
        return
        
    note = None if text == "-" else text
    await state.update_data(note=note)
    await state.set_state(AddContactForm.group)
    
    # Load user categories groups
    groups = await get_groups(message.from_user.id)
    await message.answer(
        get_text("add_contact_group", lang),
        reply_markup=group_select_keyboard(groups, default_option="Umumiy")
    )

# Handle category select from inline keyboard
@router.callback_query(AddContactForm.group, F.data.startswith("select_group:"))
async def add_contact_group_callback(call: CallbackQuery, state: FSMContext, db_user: dict):
    lang = db_user.get("language", "uz")
    group_name = call.data.split(":", 1)[1]
    is_admin = db_user.get("is_admin", 0) == 1
    
    data = await state.get_data()
    
    # Save contact
    await add_contact(
        owner_id=call.from_user.id,
        first_name=data["first_name"],
        last_name=data.get("last_name"),
        phone=data["phone"],
        email=data.get("email"),
        note=data.get("note"),
        group_name=group_name
    )
    
    await log_action(call.from_user.id, "contact_added")
    await state.clear()
    
    # Erase keyboard
    await call.message.delete()
    
    success_msg = get_text(
        "add_contact_success",
        lang,
        first_name=data["first_name"],
        last_name=data.get("last_name") or "",
        phone=data["phone"],
        email=data.get("email") or "-",
        note=data.get("note") or "-",
        group=group_name
    )
    
    await call.message.answer(success_msg, reply_markup=main_menu(lang, is_admin))
    await call.answer()

# Handle custom category entry by typing text
@router.message(AddContactForm.group)
async def add_contact_group_text(message: Message, state: FSMContext, db_user: dict):
    lang = db_user.get("language", "uz")
    group_name = message.text.strip() if message.text else "Umumiy"
    is_admin = db_user.get("is_admin", 0) == 1
    
    cancel_texts = ["❌ bekor qilish", "❌ cancel", "❌ отмена"]
    if group_name.lower() in cancel_texts:
        await state.clear()
        await message.answer("❌ Bekor qilindi.", reply_markup=main_menu(lang, is_admin))
        return
        
    # Check if category exists. If not, create it
    existing = await get_groups(message.from_user.id)
    if not any(g["name"] == group_name for g in existing):
        await add_group(message.from_user.id, group_name, "Avtomatik yaratildi")
        
    data = await state.get_data()
    
    await add_contact(
        owner_id=message.from_user.id,
        first_name=data["first_name"],
        last_name=data.get("last_name"),
        phone=data["phone"],
        email=data.get("email"),
        note=data.get("note"),
        group_name=group_name
    )
    
    await log_action(message.from_user.id, "contact_added")
    await state.clear()
    
    success_msg = get_text(
        "add_contact_success",
        lang,
        first_name=data["first_name"],
        last_name=data.get("last_name") or "",
        phone=data["phone"],
        email=data.get("email") or "-",
        note=data.get("note") or "-",
        group=group_name
    )
    
    await message.answer(success_msg, reply_markup=main_menu(lang, is_admin))

# --- EDIT CONTACT ---

@router.callback_query(F.data.startswith("edit_contact:"))
async def edit_contact_start(call: CallbackQuery, db_user: dict):
    lang = db_user.get("language", "uz")
    parts = call.data.split(":")
    contact_id = int(parts[1])
    page = int(parts[2])
    
    await call.message.edit_text(
        get_text("edit_choose_field", lang),
        reply_markup=contact_edit_fields_keyboard(contact_id, page, lang)
    )
    await call.answer()

@router.callback_query(F.data.startswith("edit_field:"))
async def edit_contact_field(call: CallbackQuery, state: FSMContext, db_user: dict):
    lang = db_user.get("language", "uz")
    parts = call.data.split(":")
    contact_id = int(parts[1])
    field = parts[2]
    page = int(parts[3])
    
    await state.update_data(edit_contact_id=contact_id, edit_field=field, edit_page=page)
    await state.set_state(EditContactForm.new_value)
    
    # Prompt
    await call.message.answer(
        get_text("edit_new_value", lang),
        reply_markup=cancel_keyboard(lang)
    )
    await call.answer()

@router.message(EditContactForm.new_value)
async def edit_contact_new_value_process(message: Message, state: FSMContext, db_user: dict):
    lang = db_user.get("language", "uz")
    val = message.text.strip() if message.text else ""
    is_admin = db_user.get("is_admin", 0) == 1
    
    cancel_texts = ["❌ bekor qilish", "❌ cancel", "❌ отмена"]
    if val.lower() in cancel_texts:
        await state.clear()
        await message.answer("❌ Tahrirlash bekor qilindi.", reply_markup=main_menu(lang, is_admin))
        return
        
    data = await state.get_data()
    contact_id = data["edit_contact_id"]
    field = data["edit_field"]
    page = data["edit_page"]
    
    # Validate according to field type
    update_data = {}
    if field == "first_name":
        if not validate_name(val):
            await message.answer(get_text("invalid_name", lang))
            return
        update_data["first_name"] = val
    elif field == "last_name":
        update_data["last_name"] = None if val == "-" else val
    elif field == "phone":
        norm_phone = validate_phone(val)
        if not norm_phone:
            await message.answer(get_text("invalid_phone", lang))
            return
        update_data["phone"] = norm_phone
    elif field == "email":
        if val != "-" and not validate_email(val):
            await message.answer(get_text("add_contact_invalid_email", lang))
            return
        update_data["email"] = None if val == "-" else val
    elif field == "note":
        update_data["note"] = None if val == "-" else val
    elif field == "group_name":
        update_data["group_name"] = val
        # Check and create group if not exists
        existing = await get_groups(message.from_user.id)
        if not any(g["name"] == val for g in existing):
            await add_group(message.from_user.id, val, "Tahrir orqali yaratildi")
            
    await update_contact(contact_id, message.from_user.id, **update_data)
    await log_action(message.from_user.id, f"contact_edited:{field}")
    await state.clear()
    
    await message.answer(get_text("edit_success", lang), reply_markup=main_menu(lang, is_admin))
    
    # View details again
    c = await get_contact_by_id(contact_id, message.from_user.id)
    if c:
        is_fav = c["is_favorite"] == 1
        fav_star = "⭐" if is_fav else "❌"
        text = get_text(
            "contact_details",
            lang,
            first_name=c["first_name"],
            last_name=c["last_name"] or "-",
            phone=c["phone"],
            email=c["email"] or "-",
            note=c["note"] or "-",
            group_name=c["group_name"],
            favorite_star=fav_star,
            created_at=c["created_at"]
        )
        await message.answer(
            text,
            reply_markup=contact_details_keyboard(contact_id, page, is_fav, lang)
        )

# --- DELETE CONTACT ---

@router.callback_query(F.data.startswith("delete_contact_confirm:"))
async def delete_contact_confirm(call: CallbackQuery, db_user: dict):
    lang = db_user.get("language", "uz")
    parts = call.data.split(":")
    contact_id = int(parts[1])
    page = int(parts[2])
    
    c = await get_contact_by_id(contact_id, call.from_user.id)
    if not c:
        await call.answer("❌ Kontakt topilmadi.", show_alert=True)
        return
        
    name = f"{c['first_name']} {c['last_name'] or ''}".strip()
    await call.message.edit_text(
        get_text("delete_confirm", lang, name=name),
        reply_markup=contact_delete_confirm_keyboard(contact_id, page, lang)
    )
    await call.answer()

@router.callback_query(F.data.startswith("delete_contact_yes:"))
async def delete_contact_execute(call: CallbackQuery, db_user: dict):
    lang = db_user.get("language", "uz")
    parts = call.data.split(":")
    contact_id = int(parts[1])
    page = int(parts[2])
    
    await delete_contact(contact_id, call.from_user.id)
    await log_action(call.from_user.id, "contact_deleted")
    await call.answer(get_text("delete_success", lang))
    
    # Reload contacts page
    total_contacts = await get_contact_count(call.from_user.id)
    if total_contacts == 0:
        await call.message.edit_text(get_text("contacts_empty", lang))
        return
        
    total_pages = math.ceil(total_contacts / PER_PAGE)
    if page > total_pages:
        page = total_pages
        
    contacts = await get_contacts(call.from_user.id, page=page, per_page=PER_PAGE)
    await call.message.edit_text(
        get_text("contacts_title", lang, page=page, total_pages=total_pages),
        reply_markup=contact_list_keyboard(contacts, page=page, total_pages=total_pages, lang=lang)
    )

# --- SEARCH CONTACTS ---

@router.message(F.text.in_({"🔍 Qidirish", "🔍 Поиск", "🔍 Search"}))
async def search_contacts_start(message: Message, state: FSMContext, db_user: dict):
    lang = db_user.get("language", "uz")
    await state.set_state(SearchForm.query)
    await message.answer(
        get_text("search_prompt", lang),
        reply_markup=cancel_keyboard(lang)
    )

@router.message(SearchForm.query)
async def search_contacts_process(message: Message, state: FSMContext, db_user: dict):
    lang = db_user.get("language", "uz")
    query = message.text.strip() if message.text else ""
    is_admin = db_user.get("is_admin", 0) == 1
    
    cancel_texts = ["❌ bekor qilish", "❌ cancel", "❌ отмена"]
    if query.lower() in cancel_texts:
        await state.clear()
        await message.answer("❌ Qidiruv bekor qilindi.", reply_markup=main_menu(lang, is_admin))
        return
        
    await log_action(message.from_user.id, f"search_run:{query[:10]}")
    await state.clear()
    
    # Search in DB
    contacts = await get_contacts(message.from_user.id, page=1, per_page=50, search=query)
    if not contacts:
        await message.answer(get_text("search_empty", lang), reply_markup=main_menu(lang, is_admin))
        return
        
    await message.answer(get_text("search_results", lang, query=query), reply_markup=main_menu(lang, is_admin))
    
    # Display matched contacts using inline menu
    total_pages = 1  # For query results we just show page 1 (up to 50 matches)
    await message.answer(
        get_text("contacts_title", lang, page=1, total_pages=total_pages),
        reply_markup=contact_list_keyboard(contacts, page=1, total_pages=total_pages, lang=lang)
    )
