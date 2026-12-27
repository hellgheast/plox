class LoxParseError(Exception):
    """Parsing error"""


class LoxRuntimeError(RuntimeError):
    """Lox interpreter runtime error"""

    def __init__(self, *args: object) -> None:
        super().__init__(*args)
        self.token = args[0]
        self.msg = args[1]
