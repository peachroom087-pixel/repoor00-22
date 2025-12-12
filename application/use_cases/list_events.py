from domain.repositories import EventRepository
from application.dto import ListEventsResponse


class ListEventsUseCase:
    def __init__(self, event_repository: EventRepository):
        self.event_repository = event_repository

    async def execute(self):
        events = await self.event_repository.get_all()
        event_list = [{"id": event.id, "name": event.name} for event in events]
        return ListEventsResponse(events=event_list)