from typing import Dict

from loxexception import LoxRuntimeError
from loxtoken import Token


class Environment:
    """Lox environment to solve variable mapping and other fun stuff"""

    def __init__(self):
        self.values: Dict[str, object] = {}

    def define(self, name: str, value: object) -> None:
        # we overwrite an existing bind
        self.values[name] = value

    def get(self, name: Token) -> object:
        if value := self.values.get(name.lexeme):
            return value
        raise LoxRuntimeError(name, f"Undefined variable {name.lexeme}.")
