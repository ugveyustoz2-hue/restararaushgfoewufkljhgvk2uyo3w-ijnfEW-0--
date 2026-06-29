# SQL queries to initialize tables

CREATE_USERS_TABLE = """
CREATE TABLE IF NOT EXISTS users (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    tg_id       INTEGER UNIQUE NOT NULL,
    username    TEXT,
    full_name   TEXT,
    phone       TEXT,
    language    TEXT DEFAULT 'uz',
    is_admin    INTEGER DEFAULT 0,
    is_blocked  INTEGER DEFAULT 0,
    is_verified INTEGER DEFAULT 0,
    created_at  DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at  DATETIME DEFAULT CURRENT_TIMESTAMP
);
"""

CREATE_CONTACTS_TABLE = """
CREATE TABLE IF NOT EXISTS contacts (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    owner_id    INTEGER NOT NULL REFERENCES users(tg_id),
    first_name  TEXT NOT NULL,
    last_name   TEXT,
    phone       TEXT NOT NULL,
    email       TEXT,
    note        TEXT,
    group_name  TEXT DEFAULT 'Umumiy',
    is_favorite INTEGER DEFAULT 0,
    created_at  DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at  DATETIME DEFAULT CURRENT_TIMESTAMP
);
"""

CREATE_GROUPS_TABLE = """
CREATE TABLE IF NOT EXISTS groups (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    owner_id    INTEGER NOT NULL REFERENCES users(tg_id),
    name        TEXT NOT NULL,
    description TEXT,
    created_at  DATETIME DEFAULT CURRENT_TIMESTAMP
);
"""

CREATE_BROADCASTS_TABLE = """
CREATE TABLE IF NOT EXISTS broadcasts (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    admin_id    INTEGER NOT NULL,
    message     TEXT NOT NULL,
    sent_count  INTEGER DEFAULT 0,
    fail_count  INTEGER DEFAULT 0,
    created_at  DATETIME DEFAULT CURRENT_TIMESTAMP
);
"""

CREATE_STATS_TABLE = """
CREATE TABLE IF NOT EXISTS stats (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    tg_id       INTEGER NOT NULL,
    action      TEXT NOT NULL,
    timestamp   DATETIME DEFAULT CURRENT_TIMESTAMP
);
"""

CREATE_REMINDERS_TABLE = """
CREATE TABLE IF NOT EXISTS reminders (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    owner_id      INTEGER NOT NULL REFERENCES users(tg_id),
    contact_id    INTEGER NOT NULL REFERENCES contacts(id) ON DELETE CASCADE,
    reminder_time DATETIME NOT NULL,
    message       TEXT,
    is_sent       INTEGER DEFAULT 0,
    created_at    DATETIME DEFAULT CURRENT_TIMESTAMP
);
"""

# Indexes
CREATE_INDEX_CONTACTS_OWNER = "CREATE INDEX IF NOT EXISTS idx_contacts_owner ON contacts(owner_id);"
CREATE_INDEX_CONTACTS_PHONE = "CREATE INDEX IF NOT EXISTS idx_contacts_phone ON contacts(phone);"
CREATE_INDEX_STATS_TG = "CREATE INDEX IF NOT EXISTS idx_stats_tg ON stats(tg_id);"
CREATE_INDEX_REMINDERS_TIME = "CREATE INDEX IF NOT EXISTS idx_reminders_time ON reminders(reminder_time);"
