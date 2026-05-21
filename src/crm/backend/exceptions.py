from typing import Self


class UnprocessableEntityError(Exception):
    def __init__(self, message: str) -> None:
        super().__init__(message)

    @classmethod
    def missing_field(cls, field: str) -> Self:
        return cls(f"Campo obrigatório: {field}")


class NotFoundError(Exception):
    pass
