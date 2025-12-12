from domain.repositories import EventRepository, RegistrationRepository
from application.dto import (
    UnregisterEventCommand, 
    SuccessResponse, 
    ErrorResponse, 
    BusinessErrorCodes
)


class UnregisterFromEventUseCase:
    def __init__(
        self, 
        event_repository: EventRepository, 
        registration_repository: RegistrationRepository
    ):
        self.event_repository = event_repository
        self.registration_repository = registration_repository

    async def execute(self, command: UnregisterEventCommand):
        # Get event to check if it exists and get its name
        event = await self.event_repository.get_by_id(command.event_id)
        if not event:
            # For simplicity, we'll treat non-existent events as not registered error
            # In real implementation, you might want a separate error code
            return ErrorResponse(
                code=BusinessErrorCodes.NOT_REGISTERED,
                event_name=f"Event {command.event_id}"
            )

        # Unregister user from event
        success = await self.registration_repository.unregister(
            user_id=command.user_id,
            event_id=command.event_id
        )

        if success:
            return SuccessResponse(event_name=event.name)
        else:
            # User was not registered for this event
            return ErrorResponse(
                code=BusinessErrorCodes.NOT_REGISTERED,
                event_name=event.name
            )