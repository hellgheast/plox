from typing import List

from expr import Expr
from loxtoken import Token


class Stmt:

    def accept[T](self, visitor: StmtVisitor[T]) -> T:
        raise NotImplementedError("Should be implemented")


class StmtVisitor[T]:

    def visitBlockStmt(self, stmt: Block) -> T:
        raise NotImplementedError("Should be implemented")

    def visitExpressionStmt(self, stmt: Expression) -> T:
        raise NotImplementedError("Should be implemented")

    def visitPrintStmt(self, stmt: Print) -> T:
        raise NotImplementedError("Should be implemented")

    def visitVarStmt(self, stmt: Var) -> T:
        raise NotImplementedError("Should be implemented")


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
