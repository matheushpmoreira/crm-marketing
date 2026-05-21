from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

from crm.backend.exceptions import NotFoundError, UnprocessableEntityError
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
        """Endpoint para busca de clientes por cidade, faixa de valor, e período disponível. Retorna a lista de todos os clientes quando todos os parâmetros forem nulos."""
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

    def get_opportunities(
        self,
        city: str | None = None,
        min_value: float | None = None,
        max_value: float | None = None,
        start_date: date | None = None,
        end_date: date | None = None,
    ) -> list[Opportunity]:
        """Endpoint para busca de oportunidades de venda por cidade, faixa de valor, e período disponível. Retorna a lista de todas as oportunidades quando todos os parâmetros forem nulos."""
        results = list(self.opportunities.values())

        if city is not None:
            expected = city.lower()
            results = [op for op in results if expected in self.clients[op.client_id].city.lower()]
        if min_value is not None:
            results = [op for op in results if self.clients[op.client_id].potential_value >= float(min_value)]
        if max_value is not None:
            results = [op for op in results if self.clients[op.client_id].potential_value <= float(max_value)]
        if start_date and end_date and start_date < end_date:
            results = [
                op for op in results if self._is_overlapping_period(start_date, end_date, op.start_date, op.end_date)
            ]

        return sorted(results, key=lambda item: (item.start_date, item.id))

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

    def post_client(
        self,
        salesman_id: str,
        name: str,
        email: str,
        phone: str,
        city: str,
        potential_value: float,
    ) -> Client:
        if salesman_id not in self.users or self.users[salesman_id].type != UserType.SALESMAN:
            raise NotFoundError(f"Vendedor não encontrado: {salesman_id}")
        if not name:
            raise UnprocessableEntityError.missing_field("name")
        if not email:
            raise UnprocessableEntityError.missing_field("email")
        if not phone:
            raise UnprocessableEntityError.missing_field("phone")
        if not city:
            raise UnprocessableEntityError.missing_field("city")
        if potential_value < 0:
            raise UnprocessableEntityError("Valor em potencial não pode ser negativo")

        client = Client(
            id=self._next_id("cli"),
            salesman_id=salesman_id,
            name=name,
            email=email,
            phone=phone,
            city=city,
            potential_value=potential_value,
        )

        self.clients[client.id] = client
        self.database.save(self)
        return client

    def post_campaign(
        self,
        manager_id: str,
        title: str,
        description: str,
        start_date: date,
        end_date: date,
        budget: float,
    ) -> Campaign:
        if manager_id not in self.users or self.users[manager_id].type != UserType.MANAGER:
            raise NotFoundError(f"Gerente não encontrado: {manager_id}")
        if not title:
            raise UnprocessableEntityError.missing_field("title")
        if not description:
            raise UnprocessableEntityError.missing_field("description")
        if start_date > end_date:
            raise UnprocessableEntityError("A data de início não pode ser posterior à data de fim.")
        if budget < 0:
            raise UnprocessableEntityError("Orçamento não pode ser negativo")

        campaign = Campaign(
            id=self._next_id("cam"),
            manager_id=manager_id,
            title=title,
            description=description,
            start_date=start_date,
            end_date=end_date,
            budget=budget,
        )

        self.campaigns[campaign.id] = campaign
        self.database.save(self)
        return campaign

    def post_opportunity(
        self,
        salesman_id: str,
        description: str,
        start_date: date,
        end_date: date,
        client_id: str,
        campaign_id: str | None = None,
    ) -> Opportunity:
        if salesman_id not in self.users or self.users[salesman_id].type != UserType.SALESMAN:
            raise NotFoundError(f"Vendedor não encontrado: {salesman_id}")
        if not description:
            raise UnprocessableEntityError.missing_field("description")
        if client_id not in self.clients:
            raise NotFoundError(f"Cliente não encontrado: {client_id}")
        if campaign_id is not None:
            if campaign_id not in self.campaigns:
                raise NotFoundError(f"Campanha não encontrada: {campaign_id}")
            campaign = self.campaigns[campaign_id]
            if start_date < campaign.start_date or end_date > campaign.end_date:
                raise UnprocessableEntityError(
                    "Período da oportunidade de venda deve estar dentro do período da campanha."
                )

        opportunity = Opportunity(
            id=self._next_id("opo"),
            salesman_id=salesman_id,
            description=description,
            start_date=start_date,
            end_date=end_date,
            client_id=client_id,
            campaign_id=campaign_id,
            status=OpportunityStatus.PENDING,
        )

        self.opportunities[opportunity.id] = opportunity
        self.database.save(self)
        return opportunity

    def post_opportunity_approve(self, manager_id: str, opportunity_id: str) -> Opportunity:
        self._set_opportunity_status(manager_id, opportunity_id, OpportunityStatus.APPROVED)
        self.database.save(self)

        return self.opportunities[opportunity_id]

    def post_opportunity_reject(self, manager_id: str, opportunity_id: str) -> Opportunity:
        self._set_opportunity_status(manager_id, opportunity_id, OpportunityStatus.REJECTED)
        self.database.save(self)

        return self.opportunities[opportunity_id]

    def post_review(
        self,
        opportunity_id: str,
        author_id: str,
        score: int,
        comment: str,
    ) -> Review:
        if opportunity_id not in self.opportunities:
            raise NotFoundError(f"Oportunidade não encontrada: {opportunity_id}")
        if not (author_id in self.clients or author_id in self.users):
            raise NotFoundError(f"Cadastro não encontrado: {author_id}")
        if not (1 <= score <= 10):
            raise UnprocessableEntityError("A nota deve ser entre 1 e 10.")
        if not comment:
            raise UnprocessableEntityError.missing_field("comment")

        review = Review(
            id=self._next_id("ava"),
            opportunity_id=opportunity_id,
            author_id=author_id,
            score=score,
            comment=comment,
        )

        self.reviews[review.id] = review
        self.database.save(self)
        return review

    def _set_opportunity_status(self, manager_id: str, opportunity_id: str, status: OpportunityStatus) -> None:
        if manager_id not in self.users or self.users[manager_id].type != UserType.MANAGER:
            raise NotFoundError(f"Gerente não encontrado: {manager_id}")
        if opportunity_id not in self.opportunities:
            raise NotFoundError(f"Oportunidade não encontrada: {opportunity_id}")

        opportunity = self.opportunities[opportunity_id]
        opportunity.status = status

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
