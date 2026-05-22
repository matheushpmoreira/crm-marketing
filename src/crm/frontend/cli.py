from __future__ import annotations

import argparse
from datetime import date

from crm.backend import Server


class CLI:
    def __init__(self, server: Server) -> None:
        self.server = server

    def run(self):
        parser = self._build_parser()
        args = parser.parse_args()

        if hasattr(args, "handler"):
            args.handler(args)
        else:
            parser.print_help()

    def _build_parser(self) -> argparse.ArgumentParser:
        parser = argparse.ArgumentParser(description="CRM para agência de marketing")
        subparsers = parser.add_subparsers(dest="resource")
        self._add_user_commands(subparsers)
        self._add_client_commands(subparsers)
        self._add_campaign_commands(subparsers)
        self._add_opportunity_commands(subparsers)
        self._add_review_commands(subparsers)

        return parser

    def _add_user_commands(self, subparsers: argparse._SubParsersAction[argparse.ArgumentParser]) -> None:
        users = subparsers.add_parser("usuario", help="gerenciamento de usuários")
        actions = users.add_subparsers(dest="action", required=True)

        add = actions.add_parser("add", help="cadastrar usuário")
        add.add_argument("--nome", required=True)
        add.add_argument("--email", required=True)
        add.add_argument("--senha", required=True)
        add.add_argument("--tipo", required=True, choices=["vendedor", "gerente"])
        add.set_defaults(handler=self._handle_add_user)

    def _add_client_commands(self, subparsers: argparse._SubParsersAction[argparse.ArgumentParser]) -> None:
        clients = subparsers.add_parser("cliente", help="gerenciamento de clientes")
        actions = clients.add_subparsers(dest="action", required=True)

        add = actions.add_parser("add", help="cadastrar cliente")
        add.add_argument("--vendedor-id", required=True)
        add.add_argument("--nome", required=True)
        add.add_argument("--email", required=True)
        add.add_argument("--telefone", required=True)
        add.add_argument("--cidade", required=True)
        add.add_argument("--valor-potencial", required=True, type=float)
        add.set_defaults(handler=self._handle_add_client)

        search = actions.add_parser("search", help="buscar clientes")
        search.add_argument("--cidade")
        search.add_argument("--valor-min", type=float)
        search.add_argument("--valor-max", type=float)
        search.add_argument("--inicio")
        search.add_argument("--fim")
        search.set_defaults(handler=self._handle_search_clients)

    def _add_campaign_commands(self, subparsers: argparse._SubParsersAction[argparse.ArgumentParser]) -> None:
        campaigns = subparsers.add_parser("campanha", help="gerenciamento de campanhas")
        actions = campaigns.add_subparsers(dest="action", required=True)

        add = actions.add_parser("add", help="cadastrar campanha")
        add.add_argument("--gerente-id", required=True)
        add.add_argument("--titulo", required=True)
        add.add_argument("--descricao", required=True)
        add.add_argument("--inicio", required=True)
        add.add_argument("--fim", required=True)
        add.add_argument("--orcamento", required=True, type=float)
        add.set_defaults(handler=self._handle_add_campaign)

    def _add_opportunity_commands(self, subparsers: argparse._SubParsersAction[argparse.ArgumentParser]) -> None:
        opportunities = subparsers.add_parser("oportunidade", help="gerenciamento de oportunidades")
        actions = opportunities.add_subparsers(dest="action", required=True)

        add = actions.add_parser("add", help="cadastrar oportunidade")
        add.add_argument("--vendedor-id", required=True)
        add.add_argument("--cliente-id", required=True)
        add.add_argument("--campanha-id")
        add.add_argument("--descricao", required=True)
        add.add_argument("--inicio", required=True)
        add.add_argument("--fim", required=True)
        add.set_defaults(handler=self._handle_add_opportunity)

        search = actions.add_parser("search", help="buscar oportunidades")
        search.add_argument("--cidade")
        search.add_argument("--valor-min", type=float)
        search.add_argument("--valor-max", type=float)
        search.add_argument("--inicio")
        search.add_argument("--fim")
        search.set_defaults(handler=self._handle_search_opportunities)

        approve = actions.add_parser("approve", help="aprovar oportunidade")
        approve.add_argument("--gerente-id", required=True)
        approve.add_argument("--oportunidade-id", required=True)
        approve.set_defaults(handler=self._handle_approve_opportunity)

        reject = actions.add_parser("reject", help="recusar oportunidade")
        reject.add_argument("--gerente-id", required=True)
        reject.add_argument("--oportunidade-id", required=True)
        reject.set_defaults(handler=self._handle_reject_opportunity)

    def _add_review_commands(self, subparsers: argparse._SubParsersAction[argparse.ArgumentParser]) -> None:
        reviews = subparsers.add_parser("avaliacao", help="avaliações de oportunidades")
        actions = reviews.add_subparsers(dest="action", required=True)

        add = actions.add_parser("add", help="cadastrar avaliação")
        add.add_argument("--oportunidade-id", required=True)
        add.add_argument("--autor-id", required=True)
        add.add_argument("--nota", required=True, type=int)
        add.add_argument("--comentario", required=True)
        add.set_defaults(handler=self._handle_add_review)

    def _handle_add_user(self, args: argparse.Namespace) -> None:
        user = self.server.post_user(args.nome, args.email, args.senha, args.tipo)
        print(user)

    def _handle_add_client(self, args: argparse.Namespace) -> None:
        client = self.server.post_client(
            salesman_id=args.vendedor_id,
            name=args.nome,
            email=args.email,
            phone=args.telefone,
            city=args.cidade,
            potential_value=args.valor_potencial,
        )

        print(client)

    def _handle_search_clients(self, args: argparse.Namespace) -> None:
        clients = self.server.get_clients(
            city=args.cidade,
            min_value=args.valor_min,
            max_value=args.valor_max,
            start_date=date.fromisoformat(args.inicio) if args.inicio else None,
            end_date=date.fromisoformat(args.fim) if args.fim else None,
        )

        print(clients)

    def _handle_add_campaign(self, args: argparse.Namespace) -> None:
        campaign = self.server.post_campaign(
            manager_id=args.gerente_id,
            title=args.titulo,
            description=args.descricao,
            start_date=date.fromisoformat(args.inicio),
            end_date=date.fromisoformat(args.fim),
            budget=args.orcamento,
        )

        print(campaign)

    def _handle_add_opportunity(self, args: argparse.Namespace) -> None:
        opportunity = self.server.post_opportunity(
            salesman_id=args.vendedor_id,
            client_id=args.cliente_id,
            campaign_id=args.campanha_id,
            description=args.descricao,
            start_date=date.fromisoformat(args.inicio),
            end_date=date.fromisoformat(args.fim),
        )

        print(opportunity)

    def _handle_search_opportunities(self, args: argparse.Namespace) -> None:
        opportunities = self.server.get_opportunities(
            city=args.cidade,
            min_value=args.valor_min,
            max_value=args.valor_max,
            start_date=date.fromisoformat(args.inicio) if args.inicio else None,
            end_date=date.fromisoformat(args.fim) if args.fim else None,
        )

        print(opportunities)

    def _handle_approve_opportunity(self, args: argparse.Namespace) -> None:
        opportunity = self.server.post_opportunity_approve(args.gerente_id, args.oportunidade_id)
        print(opportunity)

    def _handle_reject_opportunity(self, args: argparse.Namespace) -> None:
        opportunity = self.server.post_opportunity_reject(args.gerente_id, args.oportunidade_id)
        print(opportunity)

    def _handle_add_review(self, args: argparse.Namespace) -> None:
        review = self.server.post_review(
            opportunity_id=args.oportunidade_id,
            author_id=args.autor_id,
            score=args.nota,
            comment=args.comentario,
        )

        print(review)
