from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import asdict, dataclass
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
        data = asdict(self)
        data["type"] = self.type.value
        return data

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> User:
        return cls(
            id=data["id"],
            name=data["name"],
            email=data["email"],
            password=data["password"],
            type=UserType(data["type"]),
        )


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
        data = asdict(self)
        return data

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Client:
        return cls(
            id=data["id"],
            salesman_id=data["salesman_id"],
            name=data["name"],
            email=data["email"],
            phone=data["phone"],
            city=data["city"],
            potential_value=float(data["potential_value"]),
        )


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
        data = asdict(self)
        data["start_date"] = self.start_date.isoformat()
        data["end_date"] = self.end_date.isoformat()
        return data

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Campaign:
        return cls(
            id=data["id"],
            manager_id=data["manager_id"],
            title=data["title"],
            description=data["description"],
            start_date=date.fromisoformat(data["start_date"]),
            end_date=date.fromisoformat(data["end_date"]),
            budget=float(data["budget"]),
        )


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
        data = asdict(self)
        data["start_date"] = self.start_date.isoformat()
        data["end_date"] = self.end_date.isoformat()
        data["status"] = self.status.value
        return data

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Opportunity:
        return cls(
            id=data["id"],
            salesman_id=data["salesman_id"],
            client_id=data["client_id"],
            campaign_id=data["campaign_id"],
            description=data["description"],
            start_date=date.fromisoformat(data["start_date"]),
            end_date=date.fromisoformat(data["end_date"]),
            status=OpportunityStatus(data["status"]),
        )


@dataclass
class Review(Model):
    id: str
    opportunity_id: str
    author_id: str
    score: int
    comment: str

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        return data

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Review:
        return cls(
            id=data["id"],
            opportunity_id=data["opportunity_id"],
            author_id=data["author_id"],
            score=int(data["score"]),
            comment=data["comment"],
        )
