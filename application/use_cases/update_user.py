from domain.repositories import UserRepository
from application.dto import UpdateUserCommand, SuccessResponse


class UpdateUserUseCase:
    def __init__(self, user_repository: UserRepository):
        self.user_repository = user_repository

    async def execute(self, command: UpdateUserCommand) -> SuccessResponse:
        from domain.models import User
        
        user = User(
            user_id=command.user_id,
            last_name=command.last_name
        )
        
        await self.user_repository.save(user)
        
        return SuccessResponse(event_name=command.last_name)