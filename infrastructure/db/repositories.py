import aiosqlite
from typing import List, Optional
from domain.repositories import UserRepository, EventRepository, RegistrationRepository
from domain.models import User, Event, Registration


class SqliteUserRepository(UserRepository):
    def __init__(self, db_path: str):
        self.db_path = db_path

    async def get_by_id(self, user_id: int) -> Optional[User]:
        async with aiosqlite.connect(self.db_path) as db:
            async with db.execute(
                "SELECT user_id, last_name FROM users WHERE user_id = ?", (user_id,)
            ) as cursor:
                row = await cursor.fetchone()
                if row:
                    return User(user_id=row[0], last_name=row[1])
                return None

    async def save(self, user: User) -> None:
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                "INSERT OR REPLACE INTO users (user_id, last_name) VALUES (?, ?)",
                (user.user_id, user.last_name)
            )
            await db.commit()


class SqliteEventRepository(EventRepository):
    def __init__(self, db_path: str):
        self.db_path = db_path

    async def get_all(self) -> List[Event]:
        async with aiosqlite.connect(self.db_path) as db:
            async with db.execute("SELECT id, name FROM events ORDER BY name") as cursor:
                rows = await cursor.fetchall()
                return [Event(id=row[0], name=row[1]) for row in rows]

    async def get_by_id(self, event_id: int) -> Optional[Event]:
        async with aiosqlite.connect(self.db_path) as db:
            async with db.execute(
                "SELECT id, name FROM events WHERE id = ?", (event_id,)
            ) as cursor:
                row = await cursor.fetchone()
                if row:
                    return Event(id=row[0], name=row[1])
                return None


class SqliteRegistrationRepository(RegistrationRepository):
    def __init__(self, db_path: str):
        self.db_path = db_path

    async def register(self, registration: Registration) -> bool:
        async with aiosqlite.connect(self.db_path) as db:
            try:
                await db.execute(
                    "INSERT INTO registrations (user_id, event_id) VALUES (?, ?)",
                    (registration.user_id, registration.event_id)
                )
                await db.commit()
                return True
            except aiosqlite.IntegrityError:
                # User is already registered for this event
                return False

    async def unregister(self, user_id: int, event_id: int) -> bool:
        async with aiosqlite.connect(self.db_path) as db:
            async with db.execute(
                "DELETE FROM registrations WHERE user_id = ? AND event_id = ? RETURNING user_id",
                (user_id, event_id)
            ) as cursor:
                row = await cursor.fetchone()
                await db.commit()
                
                # Return True if a row was deleted (user was registered)
                return row is not None

    async def is_registered(self, user_id: int, event_id: int) -> bool:
        async with aiosqlite.connect(self.db_path) as db:
            async with db.execute(
                "SELECT 1 FROM registrations WHERE user_id = ? AND event_id = ? LIMIT 1",
                (user_id, event_id)
            ) as cursor:
                row = await cursor.fetchone()
                return row is not None

    async def get_user_registrations(self, user_id: int) -> List[int]:
        async with aiosqlite.connect(self.db_path) as db:
            async with db.execute(
                "SELECT event_id FROM registrations WHERE user_id = ?",
                (user_id,)
            ) as cursor:
                rows = await cursor.fetchall()
                return [row[0] for row in rows]