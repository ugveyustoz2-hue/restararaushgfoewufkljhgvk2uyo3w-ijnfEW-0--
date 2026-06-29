import os
import aiosqlite
from config import settings
from database.models import (
    CREATE_USERS_TABLE,
    CREATE_CONTACTS_TABLE,
    CREATE_GROUPS_TABLE,
    CREATE_BROADCASTS_TABLE,
    CREATE_STATS_TABLE,
    CREATE_REMINDERS_TABLE,
    CREATE_INDEX_CONTACTS_OWNER,
    CREATE_INDEX_CONTACTS_PHONE,
    CREATE_INDEX_STATS_TG,
    CREATE_INDEX_REMINDERS_TIME
)

async def init_db():
    # Ensure database directory exists
    db_dir = os.path.dirname(settings.DB_PATH)
    if db_dir:
        os.makedirs(db_dir, exist_ok=True)
        
    async with aiosqlite.connect(settings.DB_PATH) as db:
        # Enable foreign key support
        await db.execute("PRAGMA foreign_keys = ON;")
        
        # Execute tables creation
        await db.execute(CREATE_USERS_TABLE)
        await db.execute(CREATE_CONTACTS_TABLE)
        await db.execute(CREATE_GROUPS_TABLE)
        await db.execute(CREATE_BROADCASTS_TABLE)
        await db.execute(CREATE_STATS_TABLE)
        await db.execute(CREATE_REMINDERS_TABLE)
        
        # Execute indexes creation
        await db.execute(CREATE_INDEX_CONTACTS_OWNER)
        await db.execute(CREATE_INDEX_CONTACTS_PHONE)
        await db.execute(CREATE_INDEX_STATS_TG)
        await db.execute(CREATE_INDEX_REMINDERS_TIME)
        
        await db.commit()
