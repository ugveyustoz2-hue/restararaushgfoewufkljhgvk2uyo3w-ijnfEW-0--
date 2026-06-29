import os
import math
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, FSInputFile
from aiogram.filters import Command
from database.crud import (
    get_stats, get_users_paginated, get_users_count, get_user,
    update_user_blocked_status, update_user_admin_status, get_contact_count, log_action
)
from keyboards.inline import admin_panel_keyboard, admin_users_keyboard, admin_user_details_keyboard
from utils.system_stats import get_system_status
from config import settings

router = Router()
USERS_PER_PAGE = 10

def is_admin_check(db_user: dict | None, user_id: int) -> bool:
    if db_user and db_user.get("is_admin") == 1:
        return True
    if user_id in settings.ADMIN_IDS:
        return True
    return False

# --- COMMAND ADMIN & REPLY BUTTON ---

@router.message(Command("admin"))
@router.message(F.text == "🛠️ Admin Panel")
async def show_admin_panel(message: Message, db_user: dict | None):
    if not is_admin_check(db_user, message.from_user.id):
        await message.answer("❌ Bu buyruq faqat bot adminlari uchun.")
        return
        
    await log_action(message.from_user.id, "admin_panel_opened")
    await message.answer(
        "🛠️ **Admin boshqaruv paneliga xush kelibsiz!**\n\nKerakli bo'limni tanlang:",
        reply_markup=admin_panel_keyboard()
    )

@router.callback_query(F.data == "admin_menu")
async def show_admin_menu_callback(call: CallbackQuery, db_user: dict | None):
    if not is_admin_check(db_user, call.from_user.id):
        await call.answer("❌ Ruxsat yo'q", show_alert=True)
        return
        
    await call.message.edit_text(
        "🛠️ **Admin boshqaruv paneliga xush kelibsiz!**\n\nKerakli bo'limni tanlang:",
        reply_markup=admin_panel_keyboard()
    )
    await call.answer()

@router.callback_query(F.data == "admin_close")
async def close_admin_callback(call: CallbackQuery):
    await call.message.delete()
    await call.answer()

# --- STATISTICS PANEL ---

@router.callback_query(F.data == "admin_stats")
async def view_admin_stats(call: CallbackQuery, db_user: dict | None):
    if not is_admin_check(db_user, call.from_user.id):
        await call.answer("❌ Ruxsat yo'q", show_alert=True)
        return
        
    stats = await get_stats()
    text = (
        "📊 **Bot Foydalanish Statistikasi**\n\n"
        f"👥 Jami foydalanuvchilar: {stats['total_users']} ta\n"
        f"📋 Jami saqlangan kontaktlar: {stats['total_contacts']} ta\n\n"
        f"📈 Bugun qo'shilganlar: {stats['today_users']} ta\n"
        f"📅 Oxirgi haftada qo'shilganlar: {stats['weekly_users']} ta\n"
        f"📅 Oxirgi oyda qo'shilganlar: {stats['monthly_users']} ta"
    )
    await call.message.edit_text(text, reply_markup=admin_panel_keyboard())
    await call.answer()

# --- SYSTEM HARDWARE STATUS ---

@router.callback_query(F.data == "admin_status")
async def view_system_status(call: CallbackQuery, db_user: dict | None):
    if not is_admin_check(db_user, call.from_user.id):
        await call.answer("❌ Ruxsat yo'q", show_alert=True)
        return
        
    sys_status = get_system_status()
    text = (
        "🖥️ **Bot Server Holati**\n\n"
        f"🏁 Operatsion tizim: {sys_status['os']}\n"
        f"🕰️ Bot Uptime: {sys_status['uptime']}\n"
        f"⚡ CPU yuklanishi: {sys_status['cpu_percent']}%\n"
        f"💾 RAM yuklanishi: {sys_status['ram_used_mb']} MB / {sys_status['ram_total_mb']} MB ({sys_status['ram_percent']}%)\n"
        f"⚙️ Ushbu process RAM xotirasi: {sys_status['process_mem_mb']} MB\n"
        f"🐍 Python versiyasi: {sys_status['python_version']}"
    )
    await call.message.edit_text(text, reply_markup=admin_panel_keyboard())
    await call.answer()

# --- DOWNLOAD DATABASE BACKUP ---

@router.callback_query(F.data == "admin_backup")
async def download_db_backup(call: CallbackQuery, db_user: dict | None):
    if not is_admin_check(db_user, call.from_user.id):
        await call.answer("❌ Ruxsat yo'q", show_alert=True)
        return
        
    if not os.path.exists(settings.DB_PATH):
        await call.answer("❌ Ma'lumotlar bazasi fayli topilmadi.", show_alert=True)
        return
        
    await call.answer("💾 Zaxira fayli yuborilmoqda...")
    db_file = FSInputFile(settings.DB_PATH, filename="contacts_backup.db")
    await call.message.answer_document(
        document=db_file,
        caption="💾 Bot ma'lumotlar bazasining zaxira nusxasi (SQLite)."
    )

# --- USER MANAGER (PAGINATION) ---

@router.callback_query(F.data.startswith("admin_users:"))
async def list_bot_users(call: CallbackQuery, db_user: dict | None):
    if not is_admin_check(db_user, call.from_user.id):
        await call.answer("❌ Ruxsat yo'q", show_alert=True)
        return
        
    page = int(call.data.split(":")[1])
    total_users = await get_users_count()
    
    if total_users == 0:
        await call.answer("ℹ️ Foydalanuvchilar mavjud emas.", show_alert=True)
        return
        
    total_pages = math.ceil(total_users / USERS_PER_PAGE)
    if page < 1: page = 1
    if page > total_pages: page = total_pages
    
    users = await get_users_paginated(page=page, per_page=USERS_PER_PAGE)
    
    await call.message.edit_text(
        f"👥 **Bot foydalanuvchilari** (Sahifa {page}/{total_pages}):",
        reply_markup=admin_users_keyboard(users, page, total_pages)
    )
    await call.answer()

@router.callback_query(F.data.startswith("admin_view_user:"))
async def view_user_details_admin(call: CallbackQuery, db_user: dict | None):
    if not is_admin_check(db_user, call.from_user.id):
        await call.answer("❌ Ruxsat yo'q", show_alert=True)
        return
        
    parts = call.data.split(":")
    user_id = int(parts[1])
    page = int(parts[2])
    
    target_user = await get_user(user_id)
    if not target_user:
        await call.answer("❌ Foydalanuvchi topilmadi.", show_alert=True)
        return
        
    contacts_count = await get_contact_count(user_id)
    is_blocked = target_user["is_blocked"] == 1
    is_admin_user = target_user["is_admin"] == 1
    
    block_status = "🔴 Bloklangan" if is_blocked else "🟢 Faol"
    role_status = "👑 Admin" if is_admin_user else "👤 Foydalanuvchi"
    
    text = (
        "👤 **Foydalanuvchi Tafsilotlari**\n\n"
        f"🆔 Telegram ID: `{target_user['tg_id']}`\n"
        f"👤 Ism: {target_user['full_name']}\n"
        f"🌐 Username: @{target_user['username'] or 'yoq'}\n"
        f"📱 Telefon: {target_user['phone']}\n"
        f"🌐 Til sozlamasi: {target_user['language'].upper()}\n"
        f"📊 Saqlagan kontaktlari: {contacts_count} ta\n"
        f"🛡️ Rol: {role_status}\n"
        f"🔌 Holat: {block_status}\n"
        f"📅 Ro'yxatdan o'tgan: {target_user['created_at']}"
    )
    
    await call.message.edit_text(
        text,
        reply_markup=admin_user_details_keyboard(user_id, page, is_blocked, is_admin_user)
    )
    await call.answer()

# --- TOGGLE BLOCK STATUS ---

@router.callback_query(F.data.startswith("admin_toggle_block:"))
async def toggle_user_block(call: CallbackQuery, db_user: dict | None):
    if not is_admin_check(db_user, call.from_user.id):
        await call.answer("❌ Ruxsat yo'q", show_alert=True)
        return
        
    parts = call.data.split(":")
    user_id = int(parts[1])
    page = int(parts[2])
    
    # Prevent self-blocking
    if user_id == call.from_user.id:
        await call.answer("⚠️ O'zingizni bloklay olmaysiz!", show_alert=True)
        return
        
    target_user = await get_user(user_id)
    if not target_user:
        await call.answer("❌ Foydalanuvchi topilmadi.", show_alert=True)
        return
        
    new_blocked = 1 if target_user["is_blocked"] == 0 else 0
    await update_user_blocked_status(user_id, new_blocked)
    
    alert_txt = "🔴 Foydalanuvchi bloklandi." if new_blocked == 1 else "🔓 Blokdan chiqarildi."
    await call.answer(alert_txt, show_alert=True)
    
    # Reload details view
    target_user["is_blocked"] = new_blocked
    is_blocked = new_blocked == 1
    is_admin_user = target_user["is_admin"] == 1
    contacts_count = await get_contact_count(user_id)
    
    block_status = "🔴 Bloklangan" if is_blocked else "🟢 Faol"
    role_status = "👑 Admin" if is_admin_user else "👤 Foydalanuvchi"
    
    text = (
        "👤 **Foydalanuvchi Tafsilotlari**\n\n"
        f"🆔 Telegram ID: `{target_user['tg_id']}`\n"
        f"👤 Ism: {target_user['full_name']}\n"
        f"🌐 Username: @{target_user['username'] or 'yoq'}\n"
        f"📱 Telefon: {target_user['phone']}\n"
        f"🌐 Til sozlamasi: {target_user['language'].upper()}\n"
        f"📊 Saqlagan kontaktlari: {contacts_count} ta\n"
        f"🛡️ Rol: {role_status}\n"
        f"🔌 Holat: {block_status}\n"
        f"📅 Ro'yxatdan o'tgan: {target_user['created_at']}"
    )
    
    await call.message.edit_text(
        text,
        reply_markup=admin_user_details_keyboard(user_id, page, is_blocked, is_admin_user)
    )

# --- TOGGLE ADMIN ROLE ---

@router.callback_query(F.data.startswith("admin_toggle_role:"))
async def toggle_user_role(call: CallbackQuery, db_user: dict | None):
    if not is_admin_check(db_user, call.from_user.id):
        await call.answer("❌ Ruxsat yo'q", show_alert=True)
        return
        
    parts = call.data.split(":")
    user_id = int(parts[1])
    page = int(parts[2])
    
    # Prevent self-demotion
    if user_id == call.from_user.id:
        await call.answer("⚠️ O'z huquqingizni tushira olmaysiz!", show_alert=True)
        return
        
    target_user = await get_user(user_id)
    if not target_user:
        await call.answer("❌ Foydalanuvchi topilmadi.", show_alert=True)
        return
        
    new_admin = 1 if target_user["is_admin"] == 0 else 0
    await update_user_admin_status(user_id, new_admin)
    
    alert_txt = "👑 Admin etib tayinlandi." if new_admin == 1 else "👤 Adminlikdan olindi."
    await call.answer(alert_txt, show_alert=True)
    
    # Reload details view
    target_user["is_admin"] = new_admin
    is_blocked = target_user["is_blocked"] == 1
    is_admin_user = new_admin == 1
    contacts_count = await get_contact_count(user_id)
    
    block_status = "🔴 Bloklangan" if is_blocked else "🟢 Faol"
    role_status = "👑 Admin" if is_admin_user else "👤 Foydalanuvchi"
    
    text = (
        "👤 **Foydalanuvchi Tafsilotlari**\n\n"
        f"🆔 Telegram ID: `{target_user['tg_id']}`\n"
        f"👤 Ism: {target_user['full_name']}\n"
        f"🌐 Username: @{target_user['username'] or 'yoq'}\n"
        f"📱 Telefon: {target_user['phone']}\n"
        f"🌐 Til sozlamasi: {target_user['language'].upper()}\n"
        f"📊 Saqlagan kontaktlari: {contacts_count} ta\n"
        f"🛡️ Rol: {role_status}\n"
        f"🔌 Holat: {block_status}\n"
        f"📅 Ro'yxatdan o'tgan: {target_user['created_at']}"
    )
    
    await call.message.edit_text(
        text,
        reply_markup=admin_user_details_keyboard(user_id, page, is_blocked, is_admin_user)
    )

# --- COMMAND /SET_ADMIN <USER_ID> ---

@router.message(Command("set_admin"))
async def cmd_set_admin(message: Message, db_user: dict | None):
    # Only allow hardcoded initial admins to use this command to boot others
    if message.from_user.id not in settings.ADMIN_IDS:
        await message.answer("❌ Bu tizim buyrug'i faqat asosiy adminlar uchun.")
        return
        
    args = message.text.split()
    if len(args) < 2:
        await message.answer("⚠️ Foydalanish: `/set_admin <user_id>`", parse_mode="Markdown")
        return
        
    try:
        target_id = int(args[1])
    except ValueError:
        await message.answer("❌ User ID faqat sonlardan iborat bo'lishi kerak.")
        return
        
    target_user = await get_user(target_id)
    if not target_user:
        await message.answer("❌ Bu foydalanuvchi bot ro'yxatidan topilmadi.")
        return
        
    await update_user_admin_status(target_id, 1)
    await log_action(message.from_user.id, f"set_admin_role_for:{target_id}")
    await message.answer(f"👑 {target_user['full_name']} (ID: `{target_id}`) muvaffaqiyatli admin etib tayinlandi!", parse_mode="Markdown")
