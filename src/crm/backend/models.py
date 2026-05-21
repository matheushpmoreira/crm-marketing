from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import date
from enum import StrEnum
from typing import Any


class UserType(StrEnum):
    SALESMAN = "vendedor"
    MANAGER = "gerente"


class OpportunityStatus(StrEnum):
    PENDING = "pendente"
    APPROVED = "aprovada"
    REJECTED = "recusada"


class Model(ABC):
    @abstractmethod
    def to_dict(self) -> dict[str, Any]: ...

    @classmethod
    @abstractmethod
    def from_dict(cls, data: dict[str, Any]) -> Model: ...


@dataclass
class User(Model):
    id: str
    name: str
    email: str
    password: str
    type: UserType

    def to_dict(self) -> dict[str, Any]:
        pass

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> User:
        pass


@dataclass
class Client(Model):
    id: str
    salesman_id: str
    name: str
    email: str
    phone: str
    city: str
    potential_value: float

    def to_dict(self) -> dict[str, Any]:
        pass

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Client:
        pass


@dataclass
class Campaign(Model):
    id: str
    manager_id: str
    title: str
    description: str
    start_date: date
    end_date: date
    budget: float

    def to_dict(self) -> dict[str, Any]:
        pass

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Campaign:
        pass


@dataclass
class Opportunity(Model):
    id: str
    salesman_id: str
    client_id: str
    campaign_id: str | None
    description: str
    start_date: date
    end_date: date
    status: OpportunityStatus

    def to_dict(self) -> dict[str, Any]:
        pass

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Opportunity:
        pass


@dataclass
class Review(Model):
    id: str
    opportunity_id: str
    author_id: str
    score: int
    comment: str

    def to_dict(self) -> dict[str, Any]:
        pass

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Review:
        pass
