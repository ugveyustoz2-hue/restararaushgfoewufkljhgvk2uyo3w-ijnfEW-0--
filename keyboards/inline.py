from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder
from utils.translations import get_text

def contact_list_keyboard(contacts: list[dict], page: int, total_pages: int, lang: str = "uz") -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    
    # List contacts as buttons
    for c in contacts:
        first_name = c["first_name"]
        last_name = c["last_name"] or ""
        fav_star = "⭐ " if c["is_favorite"] == 1 else ""
        name_str = f"{fav_star}{first_name} {last_name}".strip()
        builder.row(InlineKeyboardButton(text=name_str, callback_data=f"view_contact:{c['id']}:{page}"))
        
    # Navigation row
    nav_buttons = []
    if page > 1:
        nav_buttons.append(InlineKeyboardButton(text="⬅️", callback_data=f"page:{page-1}"))
    else:
        nav_buttons.append(InlineKeyboardButton(text="❌", callback_data="close_menu"))
        
    nav_buttons.append(InlineKeyboardButton(text=f"{page}/{total_pages}", callback_data="ignore"))
    
    if page < total_pages:
        nav_buttons.append(InlineKeyboardButton(text="➡️", callback_data=f"page:{page+1}"))
    else:
        nav_buttons.append(InlineKeyboardButton(text="❌", callback_data="close_menu"))
        
    builder.row(*nav_buttons)
    return builder.as_markup()

def contact_details_keyboard(contact_id: int, page: int, is_favorite: bool, lang: str = "uz") -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    
    fav_text = get_text("btn_remove_from_fav" if is_favorite else "btn_add_to_fav", lang)
    builder.row(InlineKeyboardButton(text=fav_text, callback_data=f"fav_toggle:{contact_id}:{page}"))
    
    builder.row(
        InlineKeyboardButton(text=get_text("btn_edit", lang), callback_data=f"edit_contact:{contact_id}:{page}"),
        InlineKeyboardButton(text=get_text("btn_delete", lang), callback_data=f"delete_contact_confirm:{contact_id}:{page}")
    )
    builder.row(
        InlineKeyboardButton(text=get_text("btn_reminder", lang), callback_data=f"set_reminder:{contact_id}:{page}")
    )
    builder.row(
        InlineKeyboardButton(text=get_text("btn_back", lang), callback_data=f"page:{page}")
    )
    return builder.as_markup()

def contact_edit_fields_keyboard(contact_id: int, page: int, lang: str = "uz") -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="Ism", callback_data=f"edit_field:{contact_id}:first_name:{page}"),
        InlineKeyboardButton(text="Familiya", callback_data=f"edit_field:{contact_id}:last_name:{page}")
    )
    builder.row(
        InlineKeyboardButton(text="Telefon", callback_data=f"edit_field:{contact_id}:phone:{page}"),
        InlineKeyboardButton(text="Email", callback_data=f"edit_field:{contact_id}:email:{page}")
    )
    builder.row(
        InlineKeyboardButton(text="Eslatma", callback_data=f"edit_field:{contact_id}:note:{page}"),
        InlineKeyboardButton(text="Guruh", callback_data=f"edit_field:{contact_id}:group_name:{page}")
    )
    builder.row(InlineKeyboardButton(text=get_text("btn_back", lang), callback_data=f"view_contact:{contact_id}:{page}"))
    return builder.as_markup()

def contact_delete_confirm_keyboard(contact_id: int, page: int, lang: str = "uz") -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text=get_text("btn_yes", lang), callback_data=f"delete_contact_yes:{contact_id}:{page}"),
        InlineKeyboardButton(text=get_text("btn_no", lang), callback_data=f"view_contact:{contact_id}:{page}")
    )
    return builder.as_markup()

def groups_menu_keyboard(groups: list[dict], lang: str = "uz") -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for g in groups:
        builder.row(InlineKeyboardButton(text=f"📁 {g['name']}", callback_data=f"view_group:{g['name']}"))
    builder.row(InlineKeyboardButton(text=get_text("groups_create", lang), callback_data="create_group"))
    return builder.as_markup()

def group_details_keyboard(group_name: str, lang: str = "uz") -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text="🗑️ Guruhni o'chirish", callback_data=f"delete_group:{group_name}"))
    builder.row(InlineKeyboardButton(text="⬅️ Guruhlar ro'yxatiga", callback_data="groups_list"))
    return builder.as_markup()

def group_select_keyboard(groups: list[dict], default_option: str = "Umumiy") -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for g in groups:
        builder.row(InlineKeyboardButton(text=g['name'], callback_data=f"select_group:{g['name']}"))
    if not any(g['name'] == default_option for g in groups):
        builder.row(InlineKeyboardButton(text=default_option, callback_data=f"select_group:{default_option}"))
    return builder.as_markup()

def admin_panel_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="👥 Foydalanuvchilar", callback_data="admin_users:1"),
        InlineKeyboardButton(text="📢 Xabar tarqatish", callback_data="admin_broadcast")
    )
    builder.row(
        InlineKeyboardButton(text="📊 Statistika", callback_data="admin_stats"),
        InlineKeyboardButton(text="💾 Zaxira (Backup)", callback_data="admin_backup")
    )
    builder.row(
        InlineKeyboardButton(text="🖥️ Bot Holati (Status)", callback_data="admin_status")
    )
    return builder.as_markup()

def admin_users_keyboard(users: list[dict], page: int, total_pages: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for u in users:
        blocked_indicator = "🔴 " if u["is_blocked"] == 1 else "🟢 "
        admin_indicator = "👑 " if u["is_admin"] == 1 else ""
        name_str = f"{blocked_indicator}{admin_indicator}{u['full_name']} (@{u['username'] or 'no_user'})"
        builder.row(InlineKeyboardButton(text=name_str, callback_data=f"admin_view_user:{u['tg_id']}:{page}"))
        
    # Navigation row
    nav_buttons = []
    if page > 1:
        nav_buttons.append(InlineKeyboardButton(text="⬅️", callback_data=f"admin_users:{page-1}"))
    else:
        nav_buttons.append(InlineKeyboardButton(text="❌", callback_data="admin_close"))
        
    nav_buttons.append(InlineKeyboardButton(text=f"{page}/{total_pages}", callback_data="ignore"))
    
    if page < total_pages:
        nav_buttons.append(InlineKeyboardButton(text="➡️", callback_data=f"admin_users:{page+1}"))
    else:
        nav_buttons.append(InlineKeyboardButton(text="❌", callback_data="admin_close"))
        
    builder.row(*nav_buttons)
    builder.row(InlineKeyboardButton(text="⬅️ Admin panelga", callback_data="admin_menu"))
    return builder.as_markup()

def admin_user_details_keyboard(user_id: int, page: int, is_blocked: bool, is_admin: bool) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    block_text = "🔓 Blokdan ochish" if is_blocked else "🔒 Bloklash"
    admin_text = "⬇️ Admindan olish" if is_admin else "👑 Admin tayinlash"
    
    builder.row(
        InlineKeyboardButton(text=block_text, callback_data=f"admin_toggle_block:{user_id}:{page}"),
        InlineKeyboardButton(text=admin_text, callback_data=f"admin_toggle_role:{user_id}:{page}")
    )
    builder.row(InlineKeyboardButton(text="⬅️ Ro'yxatga qaytish", callback_data=f"admin_users:{page}"))
    return builder.as_markup()

def export_options_keyboard(lang: str = "uz") -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text=get_text("export_csv_btn", lang), callback_data="export:csv"))
    builder.row(InlineKeyboardButton(text=get_text("export_excel_btn", lang), callback_data="export:excel"))
    builder.row(InlineKeyboardButton(text=get_text("export_vcard_btn", lang), callback_data="export:vcard"))
    return builder.as_markup()
