from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING


if TYPE_CHECKING:
    from crm.backend.server import Server


class Database:
    def __init__(self, path: str | Path = ".data.json") -> None:
        self.path = Path(path)

    def load(self, server: Server) -> None:
        pass

    def save(self, server: Server) -> None:
        pass
