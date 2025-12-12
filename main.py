import asyncio
import os
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage

from infrastructure.db import SqliteUserRepository, SqliteEventRepository, SqliteRegistrationRepository
from infrastructure.telegram.bot import setup_bot_handlers
from application.use_cases.update_user import UpdateUserUseCase
from application.use_cases.register_for_event import RegisterForEventUseCase
from application.use_cases.unregister_from_event import UnregisterFromEventUseCase
from application.use_cases.list_events import ListEventsUseCase
from infrastructure.db.init_db import init_db


async def main():
    # Initialize database
    db_path = "registrations.db"
    await init_db(db_path)
    
    # Initialize repositories
    user_repo = SqliteUserRepository(db_path)
    event_repo = SqliteEventRepository(db_path)
    registration_repo = SqliteRegistrationRepository(db_path)
    
    # Initialize use cases
    update_user_uc = UpdateUserUseCase(user_repo)
    register_event_uc = RegisterForEventUseCase(event_repo, registration_repo)
    unregister_event_uc = UnregisterFromEventUseCase(event_repo, registration_repo)
    list_events_uc = ListEventsUseCase(event_repo)
    
    # Setup bot
    bot_token = os.getenv("BOT_TOKEN", "YOUR_BOT_TOKEN_HERE")  # Replace with your actual bot token
    bot = Bot(token=bot_token)
    storage = MemoryStorage()
    dp = Dispatcher(storage=storage)
    
    # Setup handlers
    router = setup_bot_handlers(
        update_user_uc,
        register_event_uc,
        unregister_event_uc,
        list_events_uc
    )
    dp.include_router(router)
    
    print("Bot is starting...")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())