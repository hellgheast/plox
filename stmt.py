from typing import List

from expr import Expr
from loxtoken import Token


class Stmt:

    def accept[T](self, visitor: StmtVisitor[T]) -> T:
        raise NotImplementedError("Should be implemented")


class StmtVisitor[T]:

    def visitBreakStmt(self, stmt: Break) -> T:
        raise NotImplementedError("Should be implemented")

    def visitBlockStmt(self, stmt: Block) -> T:
        raise NotImplementedError("Should be implemented")

    def visitExpressionStmt(self, stmt: Expression) -> T:
        raise NotImplementedError("Should be implemented")

    def visitIfStmt(self, stmt: If) -> T:
        raise NotImplementedError("Should be implemented")

    def visitPrintStmt(self, stmt: Print) -> T:
        raise NotImplementedError("Should be implemented")

    def visitVarStmt(self, stmt: Var) -> T:
        raise NotImplementedError("Should be implemented")

    def visitWhileStmt(self, stmt: While) -> T:
        raise NotImplementedError("Should be implemented")


class Break(Stmt):

    def __init__(self, keyword: Token):
        self.keyword = keyword

    def accept[T](self, visitor: StmtVisitor[T]) -> T:
        return visitor.visitBreakStmt(self)


class Block(Stmt):

    def __init__(self, statements: List[Stmt]):
        self.statements = statements

    def accept[T](self, visitor: StmtVisitor[T]) -> T:
        return visitor.visitBlockStmt(self)


class Expression(Stmt):

    def __init__(self, expression: Expr):
        self.expression = expression

    def accept[T](self, visitor: StmtVisitor[T]) -> T:
        return visitor.visitExpressionStmt(self)


class If(Stmt):

    def __init__(self, condition: Expr, thenBranch: Stmt, elseBranch: Stmt | None):
        self.condition = condition
        self.thenBranch = thenBranch
        self.elseBranch = elseBranch

    def accept[T](self, visitor: StmtVisitor[T]) -> T:
        return visitor.visitIfStmt(self)


class Print(Stmt):

    def __init__(self, expression: Expr):
        self.expression = expression

    def accept[T](self, visitor: StmtVisitor[T]) -> T:
        return visitor.visitPrintStmt(self)


class Var(Stmt):

    def __init__(self, name: Token, initializer: Expr | None):
        self.name = name
        self.initializer = initializer

    def accept[T](self, visitor: StmtVisitor[T]) -> T:
        return visitor.visitVarStmt(self)


class While(Stmt):

    def __init__(self, condition: Expr, body: Stmt):
        self.condition = condition
        self.body = body

    def accept[T](self, visitor: StmtVisitor[T]) -> T:
        return visitor.visitWhileStmt(self)
