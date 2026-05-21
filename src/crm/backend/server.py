from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

from crm.backend.models import Campaign, Client, Review, Opportunity, OpportunityStatus, User

if TYPE_CHECKING:
    from crm.backend.database import Database


class Server:
    users: dict[str, User]
    clients: dict[str, Client]
    campaigns: dict[str, Campaign]
    opportunities: dict[str, Opportunity]
    reviews: dict[str, Review]

    def __init__(self, database: Database) -> None:
        self.database = database
        database.load(self)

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

    def post_user(self) -> User:
        pass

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
