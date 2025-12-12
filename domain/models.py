from dataclasses import dataclass


@dataclass
class User:
    user_id: int
    last_name: str


@dataclass
class Event:
    id: int
    name: str


@dataclass
class Registration:
    user_id: int
    event_id: int