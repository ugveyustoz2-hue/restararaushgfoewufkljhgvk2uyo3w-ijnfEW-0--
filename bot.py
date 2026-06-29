import asyncio
import logging
import sys
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.client.default import DefaultBotProperties

from config import settings
from database.db import init_db
from utils.scheduler import init_scheduler

# Import Handlers
from handlers import (
    start,
    registration,
    settings as settings_handler,
    profile,
    group_mgmt,
    contact_mgmt,
    export,
    import_vcf,
    reminder,
    admin,
    broadcast
)

# Import Middlewares
from middlewares.auth import AuthMiddleware
from middlewares.throttling import ThrottlingMiddleware

# Logger configuration
logging.basicConfig(
    level=logging.getLevelName(settings.LOG_LEVEL),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler("bot.log", encoding="utf-8")
    ]
)
logger = logging.getLogger(__name__)

async def main():
    logger.info("Starting Contact Bot...")
    
    # Initialize database
    await init_db()
    logger.info("Database initialized successfully.")
    
    # Initialize bot client
    bot = Bot(
        token=settings.BOT_TOKEN,
        default=DefaultBotProperties(parse_mode="HTML")
    )
    
    # Initialize Dispatcher
    dp = Dispatcher(storage=MemoryStorage())
    
    # Attach Middlewares
    dp.message.middleware(AuthMiddleware())
    dp.callback_query.middleware(AuthMiddleware())
    
    # Attach Throttling (flood limit of 0.5s)
    dp.message.middleware(ThrottlingMiddleware(rate=settings.THROTTLE_RATE))
    dp.callback_query.middleware(ThrottlingMiddleware(rate=settings.THROTTLE_RATE))
    
    # Register Routers
    dp.include_routers(
        admin.router,
        broadcast.router,
        start.router,
        registration.router,
        settings_handler.router,
        profile.router,
        group_mgmt.router,
        contact_mgmt.router,
        export.router,
        import_vcf.router,
        reminder.router
    )
    
    # Initialize background scheduler (cron checks)
    init_scheduler(bot)
    
    # Skip pending updates (avoid answering backlog spam on reboot)
    await bot.delete_webhook(drop_pending_updates=True)
    
    logger.info("Bot starting polling loop...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logger.info("Bot stopped.")
