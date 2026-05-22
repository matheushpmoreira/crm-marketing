from __future__ import annotations

import argparse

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

        users = subparsers.add_parser("usuario", help="gerenciamento de usuários")
        actions = users.add_subparsers(dest="action", required=True)
        add = actions.add_parser("add", help="cadastrar usuário")
        add.add_argument("--nome", required=True)
        add.add_argument("--email", required=True)
        add.add_argument("--senha", required=True)
        add.add_argument("--tipo", required=True, choices=["vendedor", "gerente"])
        add.set_defaults(handler=self._handle_add_user)

        return parser

    def _handle_add_user(self, args: argparse.Namespace) -> None:
        user = self.server.post_user(args.nome, args.email, args.senha, args.tipo)
        print(user)
