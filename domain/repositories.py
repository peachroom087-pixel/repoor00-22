from abc import ABC, abstractmethod
from typing import List, Optional
from domain.models import User, Event, Registration


class UserRepository(ABC):
    @abstractmethod
    async def get_by_id(self, user_id: int) -> Optional[User]:
        pass

    @abstractmethod
    async def save(self, user: User) -> None:
        pass


class EventRepository(ABC):
    @abstractmethod
    async def get_all(self) -> List[Event]:
        pass

    @abstractmethod
    async def get_by_id(self, event_id: int) -> Optional[Event]:
        pass


class RegistrationRepository(ABC):
    @abstractmethod
    async def register(self, registration: Registration) -> bool:
        """Register user for event. Returns True if successful, False if already registered."""
        pass

    @abstractmethod
    async def unregister(self, user_id: int, event_id: int) -> bool:
        """Unregister user from event. Returns True if successful, False if not registered."""
        pass

    @abstractmethod
    async def is_registered(self, user_id: int, event_id: int) -> bool:
        """Check if user is registered for event."""
        pass

    @abstractmethod
    async def get_user_registrations(self, user_id: int) -> List[int]:
        """Get list of event IDs that user is registered for."""
        pass