from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, ReplyKeyboardRemove
from aiogram.fsm.context import FSMContext
from states.forms import GroupForm
from database.crud import add_group, get_groups, get_group_by_name, delete_group, get_contact_count, log_action
from keyboards.inline import groups_menu_keyboard, group_details_keyboard
from keyboards.reply import main_menu, cancel_keyboard, skip_keyboard
from utils.translations import get_text

router = Router()

@router.message(F.text.in_({"📁 Guruhlar", "📁 Группы", "📁 Groups"}))
async def list_groups_message(message: Message, db_user: dict):
    lang = db_user.get("language", "uz")
    groups = await get_groups(message.from_user.id)
    
    await log_action(message.from_user.id, "groups_listed")
    await message.answer(
        get_text("groups_title", lang),
        reply_markup=groups_menu_keyboard(groups, lang)
    )

@router.callback_query(F.data == "groups_list")
async def list_groups_callback(call: CallbackQuery, db_user: dict):
    lang = db_user.get("language", "uz")
    groups = await get_groups(call.from_user.id)
    
    await call.message.edit_text(
        get_text("groups_title", lang),
        reply_markup=groups_menu_keyboard(groups, lang)
    )
    await call.answer()

@router.callback_query(F.data == "create_group")
async def start_group_creation(call: CallbackQuery, state: FSMContext, db_user: dict):
    lang = db_user.get("language", "uz")
    await state.set_state(GroupForm.name)
    
    # Temporarily clean inline keyboard
    await call.message.answer(
        get_text("group_name_prompt", lang),
        reply_markup=cancel_keyboard(lang)
    )
    await call.answer()

@router.message(GroupForm.name)
async def process_group_name(message: Message, state: FSMContext, db_user: dict):
    lang = db_user.get("language", "uz")
    name = message.text.strip() if message.text else ""
    
    # Handle Cancel button click
    cancel_texts = ["❌ Bekor qilish", "❌ cancel", "❌ отмена"]
    if name.lower() in cancel_texts:
        await state.clear()
        is_admin = db_user.get("is_admin", 0) == 1
        await message.answer("❌ Bekor qilindi.", reply_markup=main_menu(lang, is_admin))
        return
        
    if not name or len(name) < 2 or len(name) > 30:
        await message.answer("❌ Guruh nomi 2-30 ta belgidan iborat bo'lishi kerak. Qayta kiriting:")
        return
        
    # Check if duplicate
    dup = await get_group_by_name(message.from_user.id, name)
    if dup:
        await message.answer(get_text("group_duplicate", lang))
        return
        
    await state.update_data(name=name)
    await state.set_state(GroupForm.description)
    await message.answer(
        get_text("group_desc_prompt", lang),
        reply_markup=skip_keyboard(lang)
    )

@router.message(GroupForm.description)
async def process_group_desc(message: Message, state: FSMContext, db_user: dict):
    lang = db_user.get("language", "uz")
    desc_txt = message.text.strip() if message.text else ""
    is_admin = db_user.get("is_admin", 0) == 1
    
    # Handle Cancel button click
    cancel_texts = ["❌ Bekor qilish", "❌ cancel", "❌ отмена"]
    if desc_txt.lower() in cancel_texts:
        await state.clear()
        await message.answer("❌ Bekor qilindi.", reply_markup=main_menu(lang, is_admin))
        return
        
    desc = None if desc_txt == "-" else desc_txt
    data = await state.get_data()
    name = data["name"]
    
    # Save group
    await add_group(message.from_user.id, name, desc)
    await log_action(message.from_user.id, f"group_created:{name}")
    await state.clear()
    
    await message.answer(
        get_text("group_created", lang),
        reply_markup=main_menu(lang, is_admin)
    )
    
    # List groups again
    groups = await get_groups(message.from_user.id)
    await message.answer(
        get_text("groups_title", lang),
        reply_markup=groups_menu_keyboard(groups, lang)
    )

@router.callback_query(F.data.startswith("view_group:"))
async def view_group_details(call: CallbackQuery, db_user: dict):
    lang = db_user.get("language", "uz")
    group_name = call.data.split(":", 1)[1]
    
    group = await get_group_by_name(call.from_user.id, group_name)
    if not group:
        await call.answer("❌ Guruh topilmadi.", show_alert=True)
        return
        
    count = await get_contact_count(call.from_user.id, group_name=group_name)
    desc = group.get("description") or "-"
    
    msg_text = get_text(
        "group_details",
        lang,
        name=group_name,
        description=desc,
        count=count
    )
    
    await call.message.edit_text(
        msg_text,
        reply_markup=group_details_keyboard(group_name, lang)
    )
    await call.answer()

@router.callback_query(F.data.startswith("delete_group:"))
async def process_delete_group(call: CallbackQuery, db_user: dict):
    lang = db_user.get("language", "uz")
    group_name = call.data.split(":", 1)[1]
    
    # Delete group
    await delete_group(call.from_user.id, group_name)
    await log_action(call.from_user.id, f"group_deleted:{group_name}")
    await call.answer("🗑️ Guruh o'chirildi.", show_alert=True)
    
    # Go back to groups list
    groups = await get_groups(call.from_user.id)
    await call.message.edit_text(
        get_text("groups_title", lang),
        reply_markup=groups_menu_keyboard(groups, lang)
    )
