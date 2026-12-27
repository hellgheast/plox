from typing import Any

from expr import Binary, Expr, Grouping, Literal, Ternary, Token, Unary, Visitor
from loxexception import LoxRuntimeError
from loxtoken import TokenType

type LoxValue = object | float | str | bool | None


class Interpreter(Visitor[LoxValue]):
    """Interpreter"""

    def __init__(self) -> None:
        super().__init__()

    def isTruthy(self, object: object) -> bool:
        match object:
            case None:
                return False
            case bool():
                return object
            case _:
                # Ruby like, everything is truthy
                return True

    def isEqual(self, a: object, b: object) -> bool:
        if type(a) is type(b) and a == b:
            return True
        else:
            return False

    def evaluate(self, expr: Expr) -> object:
        return expr.accept(self)

    def visitLiteralExpr(self, expr: Literal) -> object:
        return expr.value

    def visitGroupingExpr(self, expr: Grouping) -> LoxValue:
        return self.evaluate(expr.expression)

    def visitTernaryExpr(self, expr: Ternary) -> LoxValue:
        # TODO: Need how to support ternary expression
        return super().visitTernaryExpr(expr)

    # TODO: Continue Runtime error mgmt on Binary
    def visitBinaryExpr(self, expr: Binary) -> LoxValue:
        # Left to Right evaluation enforced
        left: object = self.evaluate(expr.left)
        right: object = self.evaluate(expr.right)

        match expr.operator.type, left, right:
            case TokenType.MINUS, float(a), float(b):
                return a - b
            case TokenType.PLUS, float(a), float(b):
                return a + b
            case TokenType.PLUS, str(a), str(b):
                return a + b
            case TokenType.PLUS, _, _:
                raise LoxRuntimeError(
                    expr.operator, "Operands must be two numbers or two strings."
                )
            case TokenType.SLASH, float(a), float(b):
                return a / b
            case TokenType.STAR, float(a), float(b):
                return a * b
            case TokenType.MINUS | TokenType.SLASH | TokenType.STAR, _, _:
                raise LoxRuntimeError(expr.operator, "Operands must be two numbers.")
            case TokenType.COMMA, _, _:
                return right
            case TokenType.GREATER, float(a), float(b):
                return a > b
            case TokenType.GREATER_EQUAL, float(a), float(b):
                return a >= b
            case TokenType.LESS, float(a), float(b):
                return a < b
            case TokenType.LESS_EQUAL, float(a), float(b):
                return a <= b
            case TokenType.BANG_EQUAL, a, b:
                return not self.isEqual(a, b)
            case TokenType.EQUAL_EQUAL, a, b:
                return self.isEqual(a, b)

            case _:
                # TODO: Handle runtime errors
                return None

    def visitUnaryExpr(self, expr: Unary) -> LoxValue:
        right: object = self.evaluate(expr.right)
        match expr.operator.type, right:
            case TokenType.MINUS, float(a):
                return -a
            case TokenType.MINUS, _:
                raise LoxRuntimeError(expr.operator, "Operand must be a number")
            case TokenType.BANG, a:
                return not self.isTruthy(a)
            case _:
                # TODO: Handle runtime errors
                return None
