from loxtoken import Token


class LoxParseError(Exception):
    """Parsing error"""


class LoxRuntimeError(RuntimeError):
    """Lox interpreter runtime error"""

    def __init__(self, token: Token, msg: str) -> None:
        self.token: Token = token
        self.msg = msg
