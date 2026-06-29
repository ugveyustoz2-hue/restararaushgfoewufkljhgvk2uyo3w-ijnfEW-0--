import logging
from datetime import datetime
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from aiogram import Bot
from database.crud import get_pending_reminders, mark_reminder_sent, get_user
from utils.translations import get_text

logger = logging.getLogger(__name__)
scheduler = AsyncIOScheduler()

async def check_reminders_job(bot: Bot):
    try:
        pending = await get_pending_reminders()
        for r in pending:
            reminder_id = r["id"]
            owner_id = r["owner_id"]
            contact_name = f"{r['first_name']} {r['last_name'] or ''}".strip()
            contact_phone = r["phone"]
            message = r["message"] or ""
            
            # Fetch user language setting
            db_user = await get_user(owner_id)
            lang = db_user["language"] if db_user else "uz"
            
            # Build notification text
            alert_text = get_text(
                "reminder_alert", 
                lang, 
                name=contact_name, 
                phone=contact_phone, 
                message=message
            )
            
            try:
                await bot.send_message(chat_id=owner_id, text=alert_text)
                logger.info(f"Sent reminder {reminder_id} to user {owner_id}")
            except Exception as e:
                logger.error(f"Failed to send reminder {reminder_id} to user {owner_id}: {e}")
                
            # Mark as sent regardless of success to prevent infinite loops (or retry logic if desired)
            await mark_reminder_sent(reminder_id)
            
    except Exception as e:
        logger.error(f"Error in check_reminders_job: {e}")

def init_scheduler(bot: Bot):
    # Run the reminder checker job every 10 seconds
    scheduler.add_job(
        check_reminders_job, 
        "interval", 
        seconds=10, 
        args=[bot], 
        id="reminder_checker", 
        replace_existing=True
    )
    scheduler.start()
    logger.info("Scheduler initialized.")
