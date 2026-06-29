# 📋 Telegram Contact Bot — To'liq Arxitektura Hujjati

> **Stack:** Python 3.11+ | Aiogram 3.x | SQLite (aiosqlite) | APScheduler | Redis (ixtiyoriy)  
> **Maqsad:** Ism va telefon raqam yig'uvchi, boshqaruv paneli bo'lgan professional Telegram bot

---

## 📁 Loyiha Strukturasi

```
contact_bot/
├── bot.py                   # Entry point
├── config.py                # Konfiguratsiya va environment o'zgaruvchilar
├── .env                     # Maxfiy kalitlar (git ga qo'shilmaydi)
├── requirements.txt
├── alembic/                 # DB migratsiyalar (ixtiyoriy)
│   └── versions/
│
├── database/
│   ├── __init__.py
│   ├── db.py                # Aiosqlite ulanish va init
│   ├── models.py            # SQL jadval sxemalari
│   └── crud.py              # Barcha CRUD operatsiyalar
│
├── handlers/
│   ├── __init__.py
│   ├── start.py             # /start, /help komandalar
│   ├── registration.py      # Ism + raqam yig'ish FSM
│   ├── profile.py           # Profil ko'rish/tahrirlash
│   ├── admin.py             # Admin panel
│   ├── export.py            # Ma'lumot eksport
│   ├── broadcast.py         # Xabar tarqatish
│   └── settings.py          # Foydalanuvchi sozlamalari
│
├── middlewares/
│   ├── __init__.py
│   ├── auth.py              # Foydalanuvchini DBga ro'yxatdan o'tkazish
│   ├── throttling.py        # Spam himoya
│   └── logging.py           # So'rovlarni loglash
│
├── keyboards/
│   ├── __init__.py
│   ├── reply.py             # ReplyKeyboardMarkup
│   └── inline.py            # InlineKeyboardMarkup
│
├── states/
│   ├── __init__.py
│   └── forms.py             # FSMContext holatlari
│
├── utils/
│   ├── __init__.py
│   ├── validators.py        # Telefon, ism validatsiyasi
│   ├── formatters.py        # Matn formatlash
│   ├── export_csv.py        # CSV/Excel eksport
│   ├── scheduler.py         # APScheduler vazifalar
│   └── logger.py            # Logging sozlamasi
│
└── logs/
    └── bot.log
```

---

## ⚙️ Konfiguratsiya (`config.py`)

```python
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    BOT_TOKEN: str
    ADMIN_IDS: list[int]
    DB_PATH: str = "database/contacts.db"
    LOG_LEVEL: str = "INFO"
    MAX_CONTACTS_PER_USER: int = 1000
    THROTTLE_RATE: float = 0.5          # soniyada 1 ta so'rov
    EXPORT_PATH: str = "exports/"

    class Config:
        env_file = ".env"

settings = Settings()
```

---

## 🗃️ Ma'lumotlar Bazasi Sxemasi (`database/models.py`)

```sql
-- Foydalanuvchilar jadvali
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

-- Kontaktlar jadvali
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

-- Guruhlar jadvali
CREATE TABLE IF NOT EXISTS groups (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    owner_id    INTEGER NOT NULL REFERENCES users(tg_id),
    name        TEXT NOT NULL,
    description TEXT,
    created_at  DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- Broadcast log jadvali
CREATE TABLE IF NOT EXISTS broadcasts (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    admin_id    INTEGER NOT NULL,
    message     TEXT NOT NULL,
    sent_count  INTEGER DEFAULT 0,
    fail_count  INTEGER DEFAULT 0,
    created_at  DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- Bot aktivlik statistikasi
CREATE TABLE IF NOT EXISTS stats (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    tg_id       INTEGER NOT NULL,
    action      TEXT NOT NULL,
    timestamp   DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- Indekslar (tezlashtirish uchun)
CREATE INDEX IF NOT EXISTS idx_contacts_owner ON contacts(owner_id);
CREATE INDEX IF NOT EXISTS idx_contacts_phone ON contacts(phone);
CREATE INDEX IF NOT EXISTS idx_stats_tg ON stats(tg_id);
```

---

## 🔄 FSM Holatlari (`states/forms.py`)

```python
from aiogram.fsm.state import State, StatesGroup

class RegistrationForm(StatesGroup):
    first_name  = State()   # 1. Ism
    last_name   = State()   # 2. Familiya (ixtiyoriy)
    phone       = State()   # 3. Telefon raqam

class AddContactForm(StatesGroup):
    first_name  = State()
    last_name   = State()
    phone       = State()
    email       = State()
    note        = State()
    group       = State()

class EditContactForm(StatesGroup):
    choose_field = State()
    new_value    = State()

class BroadcastForm(StatesGroup):
    message      = State()
    confirm      = State()

class SearchForm(StatesGroup):
    query        = State()

class GroupForm(StatesGroup):
    name         = State()
    description  = State()
```

---

## 🤖 20+ Bot Funksiyalari

### 👤 FOYDALANUVCHI FUNKSIYALARI (10 ta)

| # | Funksiya | Komanda/Trigger | Tavsif |
|---|----------|-----------------|--------|
| 1 | **Ro'yxatdan o'tish** | `/start` → FSM | Ism + familiya + telefon raqam ketma-ket so'raladi |
| 2 | **Kontakt qo'shish** | "➕ Kontakt qo'shish" | Yangi kontakt ma'lumotlarini kiritish |
| 3 | **Kontaktlarni ko'rish** | "📋 Kontaktlarim" | Sahifalangan ro'yxat (10 tadan) |
| 4 | **Kontakt qidirish** | "🔍 Qidirish" | Ism yoki telefon bo'yicha qidiruv |
| 5 | **Kontaktni tahrirlash** | Inline tugma | Istalgan maydonni yangilash |
| 6 | **Kontaktni o'chirish** | Inline tugma + tasdiqlash | Xavfsiz o'chirish dialogi |
| 7 | **Profil ko'rish** | "👤 Mening profilim" | O'z ma'lumotlari + statistika |
| 8 | **Guruh boshqaruvi** | "📁 Guruhlar" | Kontaktlarni guruhlarga ajratish |
| 9 | **Sevimlilar** | ⭐ tugmasi | Kontaktni sevimlilarga qo'shish/olib tashlash |
| 10 | **Til sozlamasi** | "⚙️ Sozlamalar" | UZ/RU/EN tanlash |

### 🔧 ADMIN FUNKSIYALARI (10 ta)

| # | Funksiya | Komanda/Trigger | Tavsif |
|---|----------|-----------------|--------|
| 11 | **Admin panel** | `/admin` | Bosh boshqaruv paneli |
| 12 | **Foydalanuvchilar ro'yxati** | Admin → Foydalanuvchilar | Barcha userlarni ko'rish |
| 13 | **Foydalanuvchini bloklash** | Inline tugma | User botdan foydalana olmaydi |
| 14 | **Broadcast yuborish** | Admin → Xabar tarqatish | Barcha foydalanuvchilarga xabar |
| 15 | **Statistika ko'rish** | Admin → Statistika | Kunlik/haftalik/oylik hisobot |
| 16 | **CSV eksport** | Admin → Eksport | Barcha kontaktlarni CSV/Excel yuklab olish |
| 17 | **Foydalanuvchi profilini ko'rish** | Admin → User ID | Konkret userning ma'lumotlari |
| 18 | **Ma'lumotlar bazasini zaxiralash** | Admin → Backup | `.db` faylini yuklash |
| 19 | **Bot statistikasi** | Admin → Bot holati | Server holati, xotira, uptime |
| 20 | **Admin tayinlash** | `/set_admin <user_id>` | Yangi admin qo'shish |

### 🌟 QO'SHIMCHA FUNKSIYALAR (5+ ta)

| # | Funksiya | Tavsif |
|---|----------|--------|
| 21 | **Telefon validatsiyasi** | +998 formatini tekshirish, noto'g'ri raqamni rad etish |
| 22 | **Dublikat tekshiruvi** | Bir xil raqam qayta qo'shilsa ogohlantirish |
| 23 | **Kontaktlarni import** | vCard `.vcf` fayldan import qilish |
| 24 | **Eslatma/Reminder** | Kontaktga bog'liq sana eslatmasi |
| 25 | **Throttling middleware** | Spam va flood himoyasi |
