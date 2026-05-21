from typing import Sequence

from crm.backend.server import Server


class CLI:
    def __init__(self, server: Server) -> None:
        self.server = server

    def run(self, argv: Sequence[str]):
        pass
