import pytest
import asyncio
from unittest.mock import AsyncMock, MagicMock
from domain.models import User, Event, Registration
from domain.repositories import UserRepository, EventRepository, RegistrationRepository
from application.use_cases.update_user import UpdateUserUseCase
from application.use_cases.register_for_event import RegisterForEventUseCase
from application.use_cases.unregister_from_event import UnregisterFromEventUseCase
from application.use_cases.list_events import ListEventsUseCase
from application.dto import (
    UpdateUserCommand,
    RegisterEventCommand,
    UnregisterEventCommand,
    ListEventsQuery,
    ResponseStatus,
    BusinessErrorCodes
)


class MockUserRepository(UserRepository):
    def __init__(self):
        self.users = {}

    async def get_by_id(self, user_id: int) -> User:
        return self.users.get(user_id)

    async def save(self, user: User) -> None:
        self.users[user.user_id] = user


class MockEventRepository(EventRepository):
    def __init__(self):
        self.events = {
            1: Event(id=1, name="Конференция"),
            2: Event(id=2, name="Мастер-класс"),
            3: Event(id=3, name="Вебинар")
        }

    async def get_all(self) -> list[Event]:
        return list(self.events.values())

    async def get_by_id(self, event_id: int) -> Event:
        return self.events.get(event_id)


class MockRegistrationRepository(RegistrationRepository):
    def __init__(self):
        self.registrations = set()

    async def register(self, registration: Registration) -> bool:
        key = (registration.user_id, registration.event_id)
        if key in self.registrations:
            return False
        self.registrations.add(key)
        return True

    async def unregister(self, user_id: int, event_id: int) -> bool:
        key = (user_id, event_id)
        if key in self.registrations:
            self.registrations.remove(key)
            return True
        return False

    async def is_registered(self, user_id: int, event_id: int) -> bool:
        return (user_id, event_id) in self.registrations

    async def get_user_registrations(self, user_id: int) -> list[int]:
        return [event_id for uid, event_id in self.registrations if uid == user_id]


@pytest.mark.asyncio
async def test_update_user_success():
    """Test 1: UpdateUserData - successful saving of surname"""
    user_repo = MockUserRepository()
    use_case = UpdateUserUseCase(user_repo)
    
    command = UpdateUserCommand(
        type="update_user",
        user_id=123,
        last_name="Иванов"
    )
    
    response = await use_case.execute(command)
    
    assert response.status == ResponseStatus.OK
    assert response.event_name == "Иванов"
    
    # Verify user was saved
    saved_user = await user_repo.get_by_id(123)
    assert saved_user is not None
    assert saved_user.last_name == "Иванов"
    assert saved_user.user_id == 123


@pytest.mark.asyncio
async def test_register_for_event_success():
    """Test 2: RegisterForEvent - successful registration"""
    event_repo = MockEventRepository()
    registration_repo = MockRegistrationRepository()
    use_case = RegisterForEventUseCase(event_repo, registration_repo)
    
    command = RegisterEventCommand(
        type="register_event",
        user_id=123,
        event_id=1
    )
    
    response = await use_case.execute(command)
    
    assert response.status == ResponseStatus.OK
    assert response.event_name == "Конференция"
    
    # Verify registration happened
    is_registered = await registration_repo.is_registered(123, 1)
    assert is_registered is True


@pytest.mark.asyncio
async def test_register_for_event_already_registered():
    """Test 3: RegisterForEvent - attempt to register again"""
    event_repo = MockEventRepository()
    registration_repo = MockRegistrationRepository()
    use_case = RegisterForEventUseCase(event_repo, registration_repo)
    
    # First registration
    command = RegisterEventCommand(
        type="register_event",
        user_id=123,
        event_id=1
    )
    await use_case.execute(command)
    
    # Second registration (should fail)
    response = await use_case.execute(command)
    
    assert response.status == ResponseStatus.ERROR
    assert response.code == BusinessErrorCodes.ALREADY_REGISTERED
    assert response.event_name == "Конференция"


@pytest.mark.asyncio
async def test_unregister_from_event_success():
    """Test 4: UnregisterFromEvent - successful unsubscription"""
    event_repo = MockEventRepository()
    registration_repo = MockRegistrationRepository()
    use_case = UnregisterFromEventUseCase(event_repo, registration_repo)
    
    # First register the user
    registration = Registration(user_id=123, event_id=1)
    await registration_repo.register(registration)
    
    # Then unregister
    command = UnregisterEventCommand(
        type="unregister_event",
        user_id=123,
        event_id=1
    )
    response = await use_case.execute(command)
    
    assert response.status == ResponseStatus.OK
    assert response.event_name == "Конференция"
    
    # Verify unregistration happened
    is_registered = await registration_repo.is_registered(123, 1)
    assert is_registered is False


@pytest.mark.asyncio
async def test_unregister_from_event_not_registered():
    """Test 5: UnregisterFromEvent - attempt to unsubscribe without registration"""
    event_repo = MockEventRepository()
    registration_repo = MockRegistrationRepository()
    use_case = UnregisterFromEventUseCase(event_repo, registration_repo)
    
    # Try to unregister without registering first
    command = UnregisterEventCommand(
        type="unregister_event",
        user_id=123,
        event_id=1
    )
    response = await use_case.execute(command)
    
    assert response.status == ResponseStatus.ERROR
    assert response.code == BusinessErrorCodes.NOT_REGISTERED
    assert response.event_name == "Конференция"


@pytest.mark.asyncio
async def test_list_events():
    """Test 6: ListEvents - getting list of events"""
    event_repo = MockEventRepository()
    use_case = ListEventsUseCase(event_repo)
    
    response = await use_case.execute()
    
    assert response.status == ResponseStatus.OK
    assert len(response.events) == 3
    
    # Check that events are present
    event_names = [event["name"] for event in response.events]
    assert "Конференция" in event_names
    assert "Мастер-класс" in event_names
    assert "Вебинар" in event_names