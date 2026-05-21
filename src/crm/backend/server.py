from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

from crm.backend.exceptions import UnprocessableEntityError
from crm.backend.models import Campaign, Client, Review, Opportunity, OpportunityStatus, User, UserType

if TYPE_CHECKING:
    from crm.backend.database import Database


class Server:
    users: dict[str, User]
    clients: dict[str, Client]
    campaigns: dict[str, Campaign]
    opportunities: dict[str, Opportunity]
    reviews: dict[str, Review]
    _counters: dict[str, int]

    def __init__(self, database: Database) -> None:
        self.database = database
        database.load(self)

        self._counters = {}
        self._sync_counters()

    def get_clients(
        self,
        city: str | None = None,
        min_value: float | None = None,
        max_value: float | None = None,
        start_date: date | None = None,
        end_date: date | None = None,
    ) -> list[Client]:
        results = list(self.clients.values())

        if city is not None:
            expected = city.lower()
            results = [client for client in results if expected in client.city.lower()]
        if min_value is not None:
            results = [client for client in results if client.potential_value >= min_value]
        if max_value is not None:
            results = [client for client in results if client.potential_value <= max_value]
        if start_date and end_date and start_date < end_date:
            results = [
                client for client in results if not self._has_overlapping_opportunity(client.id, start_date, end_date)
            ]

        return sorted(results, key=lambda item: item.name.lower())

    def get_opportunities(self) -> list[Opportunity]:
        pass

    def post_user(
        self,
        name: str,
        email: str,
        password: str,
        user_type: str | UserType,
    ) -> User:
        if not name:
            raise UnprocessableEntityError.missing_field("name")
        if not email:
            raise UnprocessableEntityError.missing_field("email")
        if not password:
            raise UnprocessableEntityError.missing_field("password")
        if isinstance(user_type, str) and not user_type:
            raise UnprocessableEntityError.missing_field("user_type")
        if name.lower() in password.lower():
            raise UnprocessableEntityError("A senha não pode conter o nome do usuário")

        if isinstance(user_type, str):
            user_type = UserType(user_type)

        user = User(
            id=self._next_id("usr"),
            name=name,
            email=email,
            password=password,
            type=user_type,
        )

        self.users[user.id] = user
        self.database.save(self)
        return user

    def post_client(self) -> Client:
        pass

    def post_campaign(self) -> Campaign:
        pass

    def post_opportunity(self) -> Opportunity:
        pass

    def post_opportunity_approve(self) -> Opportunity:
        pass

    def post_opportunity_reject(self) -> Opportunity:
        pass

    def post_review(self) -> Review:
        pass

    def _has_overlapping_opportunity(self, client_id: str, start: date, end: date) -> bool:
        return any(
            opportunity.client_id == client_id
            and opportunity.status != OpportunityStatus.REJECTED
            and self._is_overlapping_period(start, end, opportunity.start_date, opportunity.end_date)
            for opportunity in self.opportunities.values()
        )

    @staticmethod
    def _is_overlapping_period(start: date, end: date, other_start: date, other_end: date) -> bool:
        return start <= other_end and other_start <= end

    # Para esse sistema de IDs, me inspirei em como o Minecraft armazena entidades e distribui IDs para novas entidades.
    def _next_id(self, prefix: str) -> str:
        self._counters[prefix] += 1
        return f"{self._counters[prefix]}"

    def _sync_counters(self) -> None:
        collections = {
            "usr": self.users,
            "cli": self.clients,
            "cam": self.campaigns,
            "opo": self.opportunities,
            "ava": self.reviews,
        }

        for prefix, records in collections.items():
            self._counters[prefix] = max((int(id) for id in records), default=-1)
