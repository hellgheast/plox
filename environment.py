from loxexception import LoxRuntimeError
from loxtoken import Token


class Environment:
    """Lox environment to solve variable mapping and other fun stuff"""

    def __init__(self, enclosing: Environment | None = None) -> None:
        self.enclosing = enclosing
        self.values: dict[str, object] = {}

    def assign(self, name: Token, value: object) -> None:
        if name.lexeme in self.values:
            self.values[name.lexeme] = value
            return None

        # we lookup in enclosing environnment
        if self.enclosing is not None:
            self.enclosing.assign(name, value)
            return None

        raise LoxRuntimeError(name, f"Undefined variable {name.lexeme}.")

    def define(self, name: str, value: object) -> None:
        # we overwrite an existing bind
        self.values[name] = value

    def get(self, name: Token) -> object:
        if name.lexeme in self.values:
            return self.values[name.lexeme]

        if self.enclosing is not None:
            return self.enclosing.get(name)

        raise LoxRuntimeError(name, f"Undefined variable {name.lexeme}.")
