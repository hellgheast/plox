from loxtoken import Token


class Expr:

    def accept[T](self, visitor: ExprVisitor[T]) -> T:
        raise NotImplementedError("Should be implemented")


class ExprVisitor[T]:

    def visitTernaryExpr(self, expr: Ternary) -> T:
        raise NotImplementedError("Should be implemented")

    def visitAssignExpr(self, expr: Assign) -> T:
        raise NotImplementedError("Should be implemented")

    def visitBinaryExpr(self, expr: Binary) -> T:
        raise NotImplementedError("Should be implemented")

    def visitGroupingExpr(self, expr: Grouping) -> T:
        raise NotImplementedError("Should be implemented")

    def visitLiteralExpr(self, expr: Literal) -> T:
        raise NotImplementedError("Should be implemented")

    def visitLogicalExpr(self, expr: Logical) -> T:
        raise NotImplementedError("Should be implemented")

    def visitUnaryExpr(self, expr: Unary) -> T:
        raise NotImplementedError("Should be implemented")

    def visitVariableExpr(self, expr: Variable) -> T:
        raise NotImplementedError("Should be implemented")


class Ternary(Expr):

    def __init__(self, condition: Expr, exprIfTrue: Expr, exprIfFalse: Expr):
        self.condition = condition
        self.exprIfTrue = exprIfTrue
        self.exprIfFalse = exprIfFalse

    def accept[T](self, visitor: ExprVisitor[T]) -> T:
        return visitor.visitTernaryExpr(self)


class Assign(Expr):

    def __init__(self, name: Token, value: Expr):
        self.name = name
        self.value = value

    def accept[T](self, visitor: ExprVisitor[T]) -> T:
        return visitor.visitAssignExpr(self)


class Binary(Expr):

    def __init__(self, left: Expr, operator: Token, right: Expr):
        self.left = left
        self.operator = operator
        self.right = right

    def accept[T](self, visitor: ExprVisitor[T]) -> T:
        return visitor.visitBinaryExpr(self)


class Grouping(Expr):

    def __init__(self, expression: Expr):
        self.expression = expression

    def accept[T](self, visitor: ExprVisitor[T]) -> T:
        return visitor.visitGroupingExpr(self)


class Literal(Expr):

    def __init__(self, value: object):
        self.value = value

    def accept[T](self, visitor: ExprVisitor[T]) -> T:
        return visitor.visitLiteralExpr(self)


class Logical(Expr):

    def __init__(self, left: Expr, operator: Token, right: Expr):
        self.left = left
        self.operator = operator
        self.right = right

    def accept[T](self, visitor: ExprVisitor[T]) -> T:
        return visitor.visitLogicalExpr(self)


class Unary(Expr):

    def __init__(self, operator: Token, right: Expr):
        self.operator = operator
        self.right = right

    def accept[T](self, visitor: ExprVisitor[T]) -> T:
        return visitor.visitUnaryExpr(self)


class Variable(Expr):

    def __init__(self, name: Token):
        self.name = name

    def accept[T](self, visitor: ExprVisitor[T]) -> T:
        return visitor.visitVariableExpr(self)
