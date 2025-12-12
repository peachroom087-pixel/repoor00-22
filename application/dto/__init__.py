from enum import Enum
from pydantic import BaseModel, Field
from typing import Literal, Union


class RequestType(str, Enum):
    UPDATE_USER = "update_user"
    REGISTER_EVENT = "register_event"
    UNREGISTER_EVENT = "unregister_event"
    LIST_EVENTS = "list_events"


class BaseRequest(BaseModel):
    type: RequestType


class UpdateUserCommand(BaseRequest):
    type: Literal[RequestType.UPDATE_USER]
    user_id: int
    last_name: str


class RegisterEventCommand(BaseRequest):
    type: Literal[RequestType.REGISTER_EVENT]
    user_id: int
    event_id: int


class UnregisterEventCommand(BaseRequest):
    type: Literal[RequestType.UNREGISTER_EVENT]
    user_id: int
    event_id: int


class ListEventsQuery(BaseRequest):
    type: Literal[RequestType.LIST_EVENTS]


Command = Union[UpdateUserCommand, RegisterEventCommand, UnregisterEventCommand, ListEventsQuery]


class ResponseStatus(str, Enum):
    OK = "ok"
    ERROR = "error"


class BusinessErrorCodes(str, Enum):
    ALREADY_REGISTERED = "already_registered"
    NOT_REGISTERED = "not_registered"


class BaseResponse(BaseModel):
    status: ResponseStatus


class SuccessResponse(BaseResponse):
    status: Literal[ResponseStatus.OK] = ResponseStatus.OK
    event_name: str


class ErrorResponse(BaseResponse):
    status: Literal[ResponseStatus.ERROR] = ResponseStatus.ERROR
    code: BusinessErrorCodes
    event_name: str


Response = Union[SuccessResponse, ErrorResponse]


class ListEventsResponse(BaseResponse):
    status: Literal[ResponseStatus.OK] = ResponseStatus.OK
    events: list[dict[str, Union[str, int]]]