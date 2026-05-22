from __future__ import annotations

import json
from pathlib import Path
from typing import TYPE_CHECKING

from crm.backend import User, Client, Campaign, Opportunity, Review

if TYPE_CHECKING:
    from crm.backend.server import Server


class Database:
    def __init__(self, path: str | Path = ".data.json") -> None:
        self.path = Path(path)

    def load(self, server: Server) -> None:
        if self.path.exists():
            with self.path.open("r", encoding="utf-8") as file:
                data = json.load(file)
        else:
            data = {}
        server.users = {item.id: item for item in map(User.from_dict, data.get("users", []))}
        server.clients = {item.id: item for item in map(Client.from_dict, data.get("clients", []))}
        server.campaigns = {item.id: item for item in map(Campaign.from_dict, data.get("campaigns", []))}
        server.opportunities = {item.id: item for item in map(Opportunity.from_dict, data.get("opportunities", []))}
        server.reviews = {item.id: item for item in map(Review.from_dict, data.get("reviews", []))}

    def save(self, server: Server) -> None:
        data = {
            "users": [user.to_dict() for user in server.users.values()],
            "clients": [client.to_dict() for client in server.clients.values()],
            "campaigns": [campaign.to_dict() for campaign in server.campaigns.values()],
            "opportunities": [opportunity.to_dict() for opportunity in server.opportunities.values()],
            "reviews": [review.to_dict() for review in server.reviews.values()],
        }

        with self.path.open("w", encoding="utf-8") as file:
            json.dump(data, file, ensure_ascii=True, indent=2)
