import aiosqlite
from config import settings

DB = settings.DB_PATH

# --- USER CRUD ---

async def get_user(tg_id: int) -> dict | None:
    async with aiosqlite.connect(DB) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("SELECT * FROM users WHERE tg_id = ?", (tg_id,)) as cur:
            row = await cur.fetchone()
            return dict(row) if row else None

async def create_user(tg_id: int, username: str | None, full_name: str, phone: str, language: str = 'uz', is_admin: int = 0):
    async with aiosqlite.connect(DB) as db:
        await db.execute(
            """INSERT OR IGNORE INTO users (tg_id, username, full_name, phone, language, is_admin)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (tg_id, username, full_name, phone, language, is_admin)
        )
        await db.commit()

async def update_user_language(tg_id: int, language: str):
    async with aiosqlite.connect(DB) as db:
        await db.execute("UPDATE users SET language = ?, updated_at = CURRENT_TIMESTAMP WHERE tg_id = ?", (language, tg_id))
        await db.commit()

async def update_user_blocked_status(tg_id: int, is_blocked: int):
    async with aiosqlite.connect(DB) as db:
        await db.execute("UPDATE users SET is_blocked = ?, updated_at = CURRENT_TIMESTAMP WHERE tg_id = ?", (is_blocked, tg_id))
        await db.commit()

async def update_user_admin_status(tg_id: int, is_admin: int):
    async with aiosqlite.connect(DB) as db:
        await db.execute("UPDATE users SET is_admin = ?, updated_at = CURRENT_TIMESTAMP WHERE tg_id = ?", (is_admin, tg_id))
        await db.commit()

async def get_all_users(include_blocked: bool = False) -> list[dict]:
    async with aiosqlite.connect(DB) as db:
        db.row_factory = aiosqlite.Row
        sql = "SELECT * FROM users" if include_blocked else "SELECT * FROM users WHERE is_blocked = 0"
        async with db.execute(sql) as cur:
            rows = await cur.fetchall()
            return [dict(r) for r in rows]

async def get_users_paginated(page: int = 1, per_page: int = 10) -> list[dict]:
    offset = (page - 1) * per_page
    async with aiosqlite.connect(DB) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("SELECT * FROM users LIMIT ? OFFSET ?", (per_page, offset)) as cur:
            rows = await cur.fetchall()
            return [dict(r) for r in rows]

async def get_users_count() -> int:
    async with aiosqlite.connect(DB) as db:
        async with db.execute("SELECT COUNT(*) FROM users") as cur:
            row = await cur.fetchone()
            return row[0] if row else 0

# --- CONTACT CRUD ---

async def add_contact(owner_id: int, first_name: str, last_name: str | None, phone: str, email: str | None = None, note: str | None = None, group_name: str = "Umumiy"):
    async with aiosqlite.connect(DB) as db:
        await db.execute(
            """INSERT INTO contacts (owner_id, first_name, last_name, phone, email, note, group_name)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (owner_id, first_name, last_name, phone, email, note, group_name)
        )
        await db.commit()

async def get_contact_by_id(contact_id: int, owner_id: int) -> dict | None:
    async with aiosqlite.connect(DB) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("SELECT * FROM contacts WHERE id = ? AND owner_id = ?", (contact_id, owner_id)) as cur:
            row = await cur.fetchone()
            return dict(row) if row else None

async def get_contact_by_phone(owner_id: int, phone: str) -> dict | None:
    async with aiosqlite.connect(DB) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("SELECT * FROM contacts WHERE owner_id = ? AND phone = ?", (owner_id, phone)) as cur:
            row = await cur.fetchone()
            return dict(row) if row else None

async def get_contacts(owner_id: int, page: int = 1, per_page: int = 10, search: str | None = None, only_favorites: bool = False, group_name: str | None = None) -> list[dict]:
    offset = (page - 1) * per_page
    async with aiosqlite.connect(DB) as db:
        db.row_factory = aiosqlite.Row
        sql = "SELECT * FROM contacts WHERE owner_id = ?"
        params = [owner_id]
        
        if search:
            sql += " AND (first_name LIKE ? OR last_name LIKE ? OR phone LIKE ?)"
            s_val = f"%{search}%"
            params.extend([s_val, s_val, s_val])
            
        if only_favorites:
            sql += " AND is_favorite = 1"
            
        if group_name:
            sql += " AND group_name = ?"
            params.append(group_name)
            
        sql += " ORDER BY created_at DESC LIMIT ? OFFSET ?"
        params.extend([per_page, offset])
        
        async with db.execute(sql, params) as cur:
            rows = await cur.fetchall()
            return [dict(r) for r in rows]

async def get_contact_count(owner_id: int, search: str | None = None, only_favorites: bool = False, group_name: str | None = None) -> int:
    async with aiosqlite.connect(DB) as db:
        sql = "SELECT COUNT(*) FROM contacts WHERE owner_id = ?"
        params = [owner_id]
        
        if search:
            sql += " AND (first_name LIKE ? OR last_name LIKE ? OR phone LIKE ?)"
            s_val = f"%{search}%"
            params.extend([s_val, s_val, s_val])
            
        if only_favorites:
            sql += " AND is_favorite = 1"
            
        if group_name:
            sql += " AND group_name = ?"
            params.append(group_name)
            
        async with db.execute(sql, params) as cur:
            row = await cur.fetchone()
            return row[0] if row else 0

async def update_contact(contact_id: int, owner_id: int, **kwargs):
    allowed = {"first_name", "last_name", "phone", "email", "note", "group_name", "is_favorite"}
    fields = {k: v for k, v in kwargs.items() if k in allowed}
    if not fields:
        return
    sets = ", ".join(f"{k}=?" for k in fields)
    values = list(fields.values()) + [contact_id, owner_id]
    async with aiosqlite.connect(DB) as db:
        await db.execute(
            f"UPDATE contacts SET {sets}, updated_at=CURRENT_TIMESTAMP WHERE id=? AND owner_id=?",
            values
        )
        await db.commit()

async def delete_contact(contact_id: int, owner_id: int):
    async with aiosqlite.connect(DB) as db:
        await db.execute("DELETE FROM contacts WHERE id=? AND owner_id=?", (contact_id, owner_id))
        await db.commit()

# --- GROUP CRUD ---

async def add_group(owner_id: int, name: str, description: str | None = None):
    async with aiosqlite.connect(DB) as db:
        await db.execute(
            "INSERT INTO groups (owner_id, name, description) VALUES (?, ?, ?)",
            (owner_id, name, description)
        )
        await db.commit()

async def get_groups(owner_id: int) -> list[dict]:
    async with aiosqlite.connect(DB) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("SELECT * FROM groups WHERE owner_id = ? ORDER BY created_at ASC", (owner_id,)) as cur:
            rows = await cur.fetchall()
            return [dict(r) for r in rows]

async def get_group_by_name(owner_id: int, name: str) -> dict | None:
    async with aiosqlite.connect(DB) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("SELECT * FROM groups WHERE owner_id = ? AND name = ?", (owner_id, name)) as cur:
            row = await cur.fetchone()
            return dict(row) if row else None

async def delete_group(owner_id: int, name: str):
    async with aiosqlite.connect(DB) as db:
        # Delete group entry
        await db.execute("DELETE FROM groups WHERE owner_id = ? AND name = ?", (owner_id, name))
        # Revert group contacts to default group
        await db.execute("UPDATE contacts SET group_name = 'Umumiy' WHERE owner_id = ? AND group_name = ?", (owner_id, name))
        await db.commit()

# --- REMINDERS CRUD ---

async def add_reminder(owner_id: int, contact_id: int, reminder_time: str, message: str | None = None) -> int:
    async with aiosqlite.connect(DB) as db:
        cursor = await db.execute(
            """INSERT INTO reminders (owner_id, contact_id, reminder_time, message)
               VALUES (?, ?, ?, ?)""",
            (owner_id, contact_id, reminder_time, message)
        )
        await db.commit()
        return cursor.lastrowid

async def get_pending_reminders() -> list[dict]:
    async with aiosqlite.connect(DB) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            """SELECT r.*, c.first_name, c.last_name, c.phone 
               FROM reminders r 
               JOIN contacts c ON r.contact_id = c.id 
               WHERE r.reminder_time <= datetime('now', 'localtime') AND r.is_sent = 0"""
        ) as cur:
            rows = await cur.fetchall()
            return [dict(r) for r in rows]

async def get_contact_reminders(owner_id: int, contact_id: int) -> list[dict]:
    async with aiosqlite.connect(DB) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            "SELECT * FROM reminders WHERE owner_id = ? AND contact_id = ? AND is_sent = 0",
            (owner_id, contact_id)
        ) as cur:
            rows = await cur.fetchall()
            return [dict(r) for r in rows]

async def mark_reminder_sent(reminder_id: int):
    async with aiosqlite.connect(DB) as db:
        await db.execute("UPDATE reminders SET is_sent = 1 WHERE id = ?", (reminder_id,))
        await db.commit()

async def delete_reminder(reminder_id: int, owner_id: int):
    async with aiosqlite.connect(DB) as db:
        await db.execute("DELETE FROM reminders WHERE id = ? AND owner_id = ?", (reminder_id, owner_id))
        await db.commit()

# --- BROADCAST & LOGS ---

async def add_broadcast(admin_id: int, message: str, sent_count: int, fail_count: int):
    async with aiosqlite.connect(DB) as db:
        await db.execute(
            "INSERT INTO broadcasts (admin_id, message, sent_count, fail_count) VALUES (?, ?, ?, ?)",
            (admin_id, message, sent_count, fail_count)
        )
        await db.commit()

async def log_action(tg_id: int, action: str):
    async with aiosqlite.connect(DB) as db:
        await db.execute("INSERT INTO stats (tg_id, action) VALUES (?, ?)", (tg_id, action))
        await db.commit()

async def get_stats() -> dict:
    async with aiosqlite.connect(DB) as db:
        # Total registered users
        async with db.execute("SELECT COUNT(*) FROM users") as cur:
            total_users = (await cur.fetchone())[0]
            
        # Total contacts in bot
        async with db.execute("SELECT COUNT(*) FROM contacts") as cur:
            total_contacts = (await cur.fetchone())[0]
            
        # Users registered today
        async with db.execute("SELECT COUNT(*) FROM users WHERE date(created_at) = date('now', 'localtime')") as cur:
            today_users = (await cur.fetchone())[0]

        # Users registered weekly
        async with db.execute("SELECT COUNT(*) FROM users WHERE date(created_at) >= date('now', '-7 days', 'localtime')") as cur:
            weekly_users = (await cur.fetchone())[0]

        # Users registered monthly
        async with db.execute("SELECT COUNT(*) FROM users WHERE date(created_at) >= date('now', '-30 days', 'localtime')") as cur:
            monthly_users = (await cur.fetchone())[0]
            
        return {
            "total_users": total_users,
            "total_contacts": total_contacts,
            "today_users": today_users,
            "weekly_users": weekly_users,
            "monthly_users": monthly_users
        }
