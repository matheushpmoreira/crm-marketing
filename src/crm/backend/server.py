from __future__ import annotations
from crm.backend.models import Campaign, Client, Review, Opportunity, User


class Server:
    users: dict[str, User]
    clients: dict[str, Client]
    campaigns: dict[str, Campaign]
    opportunities: dict[str, Opportunity]
    reviews: dict[str, Review]

    def __init__(self):
        pass

    def get_clients(self) -> list[Client]:
        pass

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
