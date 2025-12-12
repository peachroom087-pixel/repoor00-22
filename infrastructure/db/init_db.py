import aiosqlite
import asyncio


async def init_db(db_path: str):
    async with aiosqlite.connect(db_path) as db:
        # Create tables
        await db.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                last_name TEXT NOT NULL
            )
        """)
        
        await db.execute("""
            CREATE TABLE IF NOT EXISTS events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE
            )
        """)
        
        await db.execute("""
            CREATE TABLE IF NOT EXISTS registrations (
                user_id INTEGER NOT NULL,
                event_id INTEGER NOT NULL,
                PRIMARY KEY (user_id, event_id)
            )
        """)
        
        # Insert some sample events
        sample_events = [
            ("Конференция разработчиков",),
            ("Мастер-класс по Python",),
            ("Вебинар о машинном обучении",),
            ("Хакатон стартапов",)
        ]
        
        for event in sample_events:
            try:
                await db.execute("INSERT OR IGNORE INTO events (name) VALUES (?)", event)
            except:
                pass  # Ignore errors for existing events
        
        await db.commit()


if __name__ == "__main__":
    asyncio.run(init_db("registrations.db"))