from domain.repositories import EventRepository, RegistrationRepository
from application.dto import (
    RegisterEventCommand, 
    SuccessResponse, 
    ErrorResponse, 
    BusinessErrorCodes
)


class RegisterForEventUseCase:
    def __init__(
        self, 
        event_repository: EventRepository, 
        registration_repository: RegistrationRepository
    ):
        self.event_repository = event_repository
        self.registration_repository = registration_repository

    async def execute(self, command: RegisterEventCommand):
        # Get event to check if it exists and get its name
        event = await self.event_repository.get_by_id(command.event_id)
        if not event:
            # For simplicity, we'll treat non-existent events as not registered error
            # In real implementation, you might want a separate error code
            return ErrorResponse(
                code=BusinessErrorCodes.NOT_REGISTERED,
                event_name=f"Event {command.event_id}"
            )

        # Check if user is already registered
        if await self.registration_repository.is_registered(command.user_id, command.event_id):
            return ErrorResponse(
                code=BusinessErrorCodes.ALREADY_REGISTERED,
                event_name=event.name
            )

        # Register user for event
        from domain.models import Registration
        registration = Registration(
            user_id=command.user_id,
            event_id=command.event_id
        )
        success = await self.registration_repository.register(registration)

        if success:
            return SuccessResponse(event_name=event.name)
        else:
            # This shouldn't happen in normal flow since we checked above,
            # but handle just in case
            return ErrorResponse(
                code=BusinessErrorCodes.ALREADY_REGISTERED,
                event_name=event.name
            )