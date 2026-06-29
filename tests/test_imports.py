import asyncio
import os
import sys

# Add root folder to python path to verify imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

async def run_tests():
    print("[TEST] Modullar va importlar tekshirilmoqda...")
    try:
        # Core imports
        from config import settings
        from database.db import init_db
        from database.crud import get_user, create_user, get_stats
        from utils.validators import validate_phone, validate_email
        from utils.translations import get_text
        from utils.system_stats import get_system_status
        from utils.vcard_parser import parse_vcard_stream
        from utils.export_csv import export_contacts_csv, export_contacts_xlsx
        from middlewares.auth import AuthMiddleware
        from middlewares.throttling import ThrottlingMiddleware
        
        # Handler imports
        from handlers import (
            start, registration, settings as settings_handler, profile, 
            group_mgmt, contact_mgmt, export, import_vcf, reminder, admin, broadcast
        )
        
        print("[SUCCESS] Hamma modullar va handlerlar muvaffaqiyatli import qilindi!")
    except Exception as e:
        print(f"[ERROR] Import xatoligi: {e}")
        sys.exit(1)
        
    print("\n[TEST] Database initializatsiya qilinishi test qilinmoqda...")
    # Change DB path dynamically for test environment to avoid touching production DB
    from config import settings
    settings.DB_PATH = "database/test_contacts.db"
    
    try:
        from database.db import init_db
        await init_db()
        print("[SUCCESS] SQLite jadvallari va indekslari muvaffaqiyatli yaratildi!")
        
        # Test validators
        print("\n[TEST] Validatorlar test qilinmoqda...")
        from utils.validators import validate_phone, validate_email
        assert validate_phone("901234567") == "+998901234567"
        assert validate_phone("+998998887766") == "+998998887766"
        assert validate_phone("invalid") is None
        assert validate_email("test@mail.com") is True
        assert validate_email("invalid-email") is False
        print("[SUCCESS] Validatorlar muvaffaqiyatli ishlamoqda!")
        
        # Clean up test DB
        if os.path.exists(settings.DB_PATH):
            os.remove(settings.DB_PATH)
            print("[INFO] Test database o'chirildi.")
            
        print("\n[SUCCESS] BARCHA TESTLAR MUVAFFAQIYATLI YAKUNLANDI!")
        
    except Exception as e:
        print(f"[ERROR] Test xatoligi: {e}")
        if os.path.exists("database/test_contacts.db"):
            os.remove("database/test_contacts.db")
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(run_tests())
