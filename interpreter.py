from typing import List, Never

from environment import Environment
from expr import (
    Assign,
    Binary,
    Expr,
    ExprVisitor,
    Grouping,
    Literal,
    Logical,
    Ternary,
    Token,
    Unary,
    Variable,
)
from loxexception import LoxBreakFlowCtrl, LoxRuntimeError
from loxtoken import TokenType
from stmt import Block, Break, Expression, If, Print, Stmt, StmtVisitor, Var, While

type LoxValue = object | float | str | bool | None


class Interpreter(ExprVisitor[LoxValue], StmtVisitor[None]):
    """Interpreter"""

    def __init__(self, lox) -> None:
        self.lox = lox
        self.environment = Environment()
        super().__init__()

    def isTruthy(self, value: object) -> bool:
        match value:
            case None:
                return False
            case bool():
                return value
            case _:
                # Ruby like, everything is truthy
                return True

    def isEqual(self, a: object, b: object) -> bool:
        if type(a) is type(b) and a == b:
            return True
        else:
            return False

    def stringify(self, value: object) -> str:

        match value:
            case None:
                return "nil"
            case True:
                return "true"
            case False:
                return "false"
            case float():
                # trim the .0
                # not great design decision to handle integer as floats.
                txt = str(value)
                if txt.endswith(".0"):
                    txt = txt[:-2]
                return txt
            case _:
                return str(value)

    def evaluate(self, expr: Expr) -> object:
        return expr.accept(self)

    def execute(self, statement: Stmt) -> None:
        return statement.accept(self)

    def executeBlock(self, statements: List[Stmt], environment: Environment) -> None:
        # basically a hack to avoid to propagate the environnement python variable across the visitor
        previous: Environment = self.environment
        try:
            self.environment = environment
            for statement in statements:
                self.execute(statement)
        finally:
            self.environment = previous

    def interpret(self, statements: List[Stmt]) -> None:
        try:
            for statement in statements:
                self.execute(statement)
        except LoxRuntimeError as e:
            self.lox.runtimeError(e)

    def visitLiteralExpr(self, expr: Literal) -> object:
        return expr.value

    def visitGroupingExpr(self, expr: Grouping) -> LoxValue:
        return self.evaluate(expr.expression)

    def visitTernaryExpr(self, expr: Ternary) -> LoxValue:
        comparison: object = self.evaluate(expr.condition)
        # TODO: enforce that the comparison result is a boolean ?
        # Lazy evaluation
        if self.isTruthy(comparison):
            return self.evaluate(expr.exprIfTrue)
        else:
            return self.evaluate(expr.exprIfFalse)

    def visitLogicalExpr(self, expr: Logical) -> LoxValue:
        # Check if "or" or "and" and do short-circuit
        left: object = self.evaluate(expr.left)
        if expr.operator.type == TokenType.OR:
            if self.isTruthy(left):
                return left
        elif expr.operator.type == TokenType.AND:
            # for the momment only AND exist as an alternative
            if not self.isTruthy(left):
                return left
        return self.evaluate(expr.right)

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
            case TokenType.PLUS, str(a), float(b):
                return a + self.stringify(b)
            case TokenType.PLUS, float(a), str(b):
                return self.stringify(a) + b
            case TokenType.PLUS, _, _:
                raise LoxRuntimeError(
                    expr.operator,
                    "Operands must be two numbers or at least one string.",
                )
            case TokenType.SLASH, float(a), float(b):
                if b != 0:
                    return a / b
                else:
                    raise LoxRuntimeError(
                        expr.operator,
                        f"Division by zero detected.",
                    )
            case TokenType.STAR, float(a), float(b):
                return a * b
            case TokenType.COMMA, _, _:
                # TODO: How to handle unexpected operators ?
                return right
            case TokenType.GREATER, float(a), float(b):
                return a > b
            case TokenType.GREATER, str(a), str(b):
                return a > b
            case TokenType.GREATER_EQUAL, float(a), float(b):
                return a >= b
            case TokenType.GREATER_EQUAL, str(a), str(b):
                return a >= b
            case TokenType.LESS, float(a), float(b):
                return a < b
            case TokenType.LESS, str(a), str(b):
                return a < b
            case TokenType.LESS_EQUAL, float(a), float(b):
                return a <= b
            case TokenType.LESS_EQUAL, str(a), str(b):
                return a <= b
            case TokenType.BANG_EQUAL, a, b:
                return not self.isEqual(a, b)
            case TokenType.EQUAL_EQUAL, a, b:
                return self.isEqual(a, b)
            case (
                TokenType.LESS_EQUAL
                | TokenType.LESS
                | TokenType.GREATER
                | TokenType.GREATER_EQUAL
                | TokenType.MINUS
                | TokenType.SLASH
                | TokenType.STAR,
                _,
                _,
            ):
                raise LoxRuntimeError(
                    expr.operator, "Operands must be two numbers ot two strings."
                )

            case _:
                raise LoxRuntimeError(
                    expr.operator, f"Unexpected binary operator. l:{left} r:{right}"
                )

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
                raise LoxRuntimeError(
                    expr.operator, f"Unexpected unary operator. r:{right}"
                )

    def visitBreakStmt(self, stmt: Break) -> Never:
        raise LoxBreakFlowCtrl()

    def visitBlockStmt(self, stmt: Block) -> None:
        self.executeBlock(stmt.statements, Environment(self.environment))
        return None

    def visitExpressionStmt(self, stmt: Expression) -> None:
        self.evaluate(stmt.expression)
        return None

    def visitPrintStmt(self, stmt: Print) -> None:
        value: object = self.evaluate(stmt.expression)
        print(self.stringify(value))
        return None

    def visitVarStmt(self, stmt: Var) -> None:
        if stmt.initializer is None:
            self.environment.define(stmt.name.lexeme)
        else:
            self.environment.define(stmt.name.lexeme, self.evaluate(stmt.initializer))
        return None

    def visitVariableExpr(self, expr: Variable) -> LoxValue:
        return self.environment.get(expr.name)

    def visitAssignExpr(self, expr: Assign) -> object:
        value: object = self.evaluate(expr.value)
        self.environment.assign(expr.name, value)
        return value

    def visitIfStmt(self, stmt: If) -> None:
        if self.isTruthy(self.evaluate(stmt.condition)):
            self.execute(stmt.thenBranch)
        elif stmt.elseBranch is not None:
            self.execute(stmt.elseBranch)
        return None

    def visitWhileStmt(self, stmt: While) -> None:
        while self.isTruthy(self.evaluate(stmt.condition)):
            try:
                self.execute(stmt.body)
            # Use exception to manipulate flow control
            except LoxBreakFlowCtrl:
                break
        return None
