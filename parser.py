from typing import List, Never

from expr import (
    Assign,
    Binary,
    Expr,
    Grouping,
    Literal,
    Logical,
    Ternary,
    Unary,
    Variable,
)
from loxexception import LoxParseError
from loxtoken import Token, TokenType
from stmt import Block, Break, Expression, If, Print, Stmt, Var, While


class Parser:
    """Lox code parser
    We implement the grammar rules in a top-down/recursive desecent parser"""

    def __init__(self, lox, tokens: List[Token]) -> None:
        self.lox = lox
        # Flat sequences of tokens
        self.tokens: List[Token] = tokens
        # Current token
        self.current: int = 0
        # interactive mode needs some specific AST transformation
        self.interactiveMode: bool = False
        # counter of loops for break statement tracking
        self.loopDepth: int = 0

    def parse(self, interactiveMode: bool = False) -> List[Stmt] | None:
        statements: List[Stmt] = []
        self.interactiveMode = interactiveMode
        try:
            while not self.isAtEnd():
                statements.append(self.declaration())
            return statements
        except LoxParseError:
            print("Parse error")
            return None

    def declaration(self) -> Stmt | None:
        try:
            if self.match(TokenType.VAR):
                return self.varDeclaration()
            return self.statement()
        except LoxParseError:
            self.synchronize()
            return None

    def varDeclaration(self) -> Stmt:
        name: Token = self.consume(TokenType.IDENTIFIER, "Expect a variable name.")
        initializer: Expr | None = None
        if self.match(TokenType.EQUAL):
            initializer = self.expression()

        self.consume(TokenType.SEMICOLON, "Expect ';' after variable declaration.")
        return Var(name, initializer)

    def statement(self) -> Stmt:
        if self.match(TokenType.FOR):
            return self.forStatement()
        elif self.match(TokenType.IF):
            return self.ifStatement()
        elif self.match(TokenType.PRINT):
            return self.printStatement()
        elif self.match(TokenType.WHILE):
            return self.whileStatement()
        elif self.match(TokenType.BREAK):
            return self.breakStatement()
        elif self.match(TokenType.LEFT_BRACE):
            return Block(self.block())
        return self.expressionStatement()

    def breakStatement(self) -> Stmt:
        # Check if the condition are fine
        breakToken: Token = self.previous()
        self.consume(TokenType.SEMICOLON, "Expect ';' after 'break'.")
        if self.loopDepth == 0:
            self.error(breakToken, "Break outside of loop.")
        return Break(breakToken)

    def loopBody(self) -> Stmt:
        """Small helper tracking the depth of the loop and resolving the body of a loop"""
        self.loopDepth += 1
        try:
            return self.statement()
        finally:
            self.loopDepth -= 1

    def forStatement(self) -> Stmt:
        self.consume(TokenType.LEFT_PAREN, "Expect '(' after 'for'.")
        initializer: Stmt | None = None
        if self.match(TokenType.SEMICOLON):
            initializer = None
        elif self.match(TokenType.VAR):
            initializer = self.varDeclaration()
        else:
            initializer = self.expressionStatement()

        condition: Expr | None = None
        if not self.check(TokenType.SEMICOLON):
            # we have an expression to process, the execution condition
            condition = self.expression()
        self.consume(TokenType.SEMICOLON, "Expect ';' after loop condition.")

        increment: Expr | None = None
        if not self.check(TokenType.RIGHT_PAREN):
            # we have an expression to process, the increment post-fix
            increment = self.expression()
        self.consume(TokenType.RIGHT_PAREN, "Expect ')' after for clause.")

        body: Stmt = self.loopBody()

        # Build backward the while loop with the initialization and the rest
        if increment != None:
            body = Block([body, Expression(increment)])

        if condition == None:
            condition = Literal(True)
        body = While(condition, body)

        if initializer != None:
            body = Block([initializer, body])

        return body

    def whileStatement(self) -> Stmt:
        self.consume(TokenType.LEFT_PAREN, "Expect '(' after 'while'.")
        condition: Expr = self.expression()
        self.consume(TokenType.RIGHT_PAREN, "Expect ') after while condition.'")
        body: Stmt = self.loopBody()
        return While(condition, body)

    def ifStatement(self) -> Stmt:
        self.consume(TokenType.LEFT_PAREN, "Expect '(' after 'if'.")
        condition: Expr = self.expression()
        self.consume(TokenType.RIGHT_PAREN, "Expect ') after if condition.'")
        thenBranch: Stmt = self.statement()
        elseBranch: Stmt | None = None
        if self.match(TokenType.ELSE):
            elseBranch = self.statement()
        return If(condition, thenBranch, elseBranch)

    def block(self) -> List[Stmt]:
        statements: List[Stmt] = []
        while not self.check(TokenType.RIGHT_BRACE) and not self.isAtEnd():
            statements.append(self.declaration())
        self.consume(TokenType.RIGHT_BRACE, "Expect '}' after block.")
        return statements

    def printStatement(self) -> Stmt:
        value: Expr = self.expression()
        self.consume(TokenType.SEMICOLON, "Expect ';' after value.")
        return Print(value)

    def expressionStatement(self) -> Stmt:
        expr: Expr = self.expression()
        if self.interactiveMode and self.isAtEnd():
            return Print(expr)
        else:
            self.consume(TokenType.SEMICOLON, "Expect ';' after value.")
            return Expression(expr)

    def expression(self) -> Expr:
        return self.comma()

    def comma(self) -> Expr:
        expr: Expr = self.assignment()
        while self.match(TokenType.COMMA):
            operator: Token = self.previous()
            right: Expr = self.assignment()
            expr = Binary(expr, operator, right)

        return expr

    def assignment(self) -> Expr:
        expr: Expr = self.ternary()
        if self.match(TokenType.EQUAL):
            equals: Token = self.previous()
            value: Expr = self.assignment()
            if isinstance(expr, Variable):
                name: Token = expr.name
                return Assign(name, value)

            self.error(equals, "Invalid assignment target.")

        return expr

    def ternary(self) -> Expr:
        expr: Expr = self.logicOr()
        if self.match(TokenType.QUESTION_MARK):
            exprIfTrue: Expr = self.expression()
            self.consume(TokenType.COLON, "Expect ':' after ternary conditional.")
            exprIfFalse: Expr = self.ternary()
            expr = Ternary(expr, exprIfTrue, exprIfFalse)

        return expr

    def logicOr(self) -> Expr:
        expr: Expr = self.logicAnd()
        while self.match(TokenType.OR):
            operator: Token = self.previous()
            right: Expr = self.logicAnd()
            expr = Logical(expr, operator, right)
        return expr

    def logicAnd(self) -> Expr:
        expr: Expr = self.equality()
        while self.match(TokenType.AND):
            operator: Token = self.previous()
            right: Expr = self.equality()
            expr = Logical(expr, operator, right)
        return expr

    def equality(self) -> Expr:
        expr: Expr = self.comparison()

        while self.match(TokenType.BANG_EQUAL, TokenType.EQUAL_EQUAL):
            operator: Token = self.previous()
            right: Expr = self.comparison()
            expr = Binary(expr, operator, right)

        return expr

    def comparison(self) -> Expr:
        expr: Expr = self.term()

        while self.match(
            TokenType.GREATER,
            TokenType.GREATER_EQUAL,
            TokenType.LESS,
            TokenType.LESS_EQUAL,
        ):
            operator: Token = self.previous()
            right: Expr = self.term()
            expr = Binary(expr, operator, right)

        return expr

    def term(self) -> Expr:
        expr: Expr = self.factor()

        while self.match(TokenType.PLUS, TokenType.MINUS):
            operator: Token = self.previous()
            right: Expr = self.factor()
            expr = Binary(expr, operator, right)

        return expr

    def factor(self) -> Expr:
        expr: Expr = self.unary()

        while self.match(TokenType.SLASH, TokenType.STAR):
            operator: Token = self.previous()
            right: Expr = self.unary()
            expr = Binary(expr, operator, right)

        return expr

    def unary(self) -> Expr:
        if self.match(TokenType.BANG, TokenType.MINUS):
            operator: Token = self.previous()
            right: Expr = self.unary()
            return Unary(operator, right)

        return self.primary()

    def errorProduction(self) -> Expr:
        # Error production matching
        if self.current > 0 and self.previous().type == TokenType.EQUAL:
            operator: Token = self.previous()
            raise self.error(operator, "Missing right-hand operand")
        elif self.match(TokenType.COMMA):
            operator: Token = self.previous()
            self.error(operator, "Missing left-hand operand")
            return self.assignment()
        elif self.match(TokenType.EQUAL):
            operator: Token = self.previous()
            self.error(operator, "Missing left-hand operand")
            return self.assignment()
        elif self.match(TokenType.QUESTION_MARK):
            operator: Token = self.previous()
            self.error(operator, "Missing left-hand condition")
            self.expression()  # Parse any truthful expression or raise an error
            self.consume(TokenType.COLON, "Expect ':' after ternary conditional.")
            return self.ternary()
        elif self.match(TokenType.BANG_EQUAL, TokenType.EQUAL_EQUAL):
            operator: Token = self.previous()
            self.error(operator, "Missing left-hand operand")
            return self.comparison()
        elif self.match(
            TokenType.GREATER,
            TokenType.GREATER_EQUAL,
            TokenType.LESS,
            TokenType.LESS_EQUAL,
        ):
            operator: Token = self.previous()
            self.error(operator, "Missing left-hand operand")
            return self.term()
        elif self.match(TokenType.PLUS):
            operator: Token = self.previous()
            self.error(operator, "Missing left-hand operand")
            return self.factor()
        elif self.match(TokenType.SLASH, TokenType.STAR):
            operator: Token = self.previous()
            self.error(operator, "Missing left-hand operand")
            return self.unary()
        else:
            raise self.error(self.peek(), "Expect expression")

    def primary(self) -> Expr:

        if self.match(TokenType.FALSE):
            return Literal(False)
        elif self.match(TokenType.TRUE):
            return Literal(True)
        elif self.match(TokenType.NIL):
            return Literal(None)
        elif self.match(TokenType.NUMBER, TokenType.STRING):
            return Literal(self.previous().literal)
        elif self.match(TokenType.IDENTIFIER):
            return Variable(self.previous())
        elif self.match(TokenType.LEFT_PAREN):
            expr: Expr = self.expression()
            self.consume(TokenType.RIGHT_PAREN, "Expect ')' after expression.")
            return Grouping(expr)
        else:
            return self.errorProduction()

    # Helper functions
    def match(self, *args: TokenType) -> bool:
        """Check if the current token matches any of the given TokenTypes"""
        for type in args:
            if self.check(type):
                self.advance()
                return True
        return False

    def consume(self, type: TokenType, msg: str) -> Token:
        if self.check(type):
            return self.advance()
        raise self.error(self.peek(), msg)

    def check(self, type: TokenType) -> bool:
        if self.isAtEnd():
            return False
        return self.peek().type == type

    def advance(self) -> Token:
        if not self.isAtEnd():
            self.current += 1
        return self.previous()

    def isAtEnd(self) -> bool:
        return self.peek().type == TokenType.EOF

    def peek(self) -> Token:
        return self.tokens[self.current]

    def previous(self) -> Token:
        return self.tokens[self.current - 1]

    def error(self, token: Token, msg: str) -> Exception:
        self.lox.error(token, msg)
        return LoxParseError("")

    def synchronize(self) -> None:
        """Discard tokens until we found a statement boundary"""
        self.advance()
        while not self.isAtEnd():
            if self.previous().type == TokenType.SEMICOLON:
                # we are at the end of a statement so we synchronize
                return
            match self.peek().type:
                # we've found a keyword, we can use it as a synchronization point
                case (
                    TokenType.CLASS
                    | TokenType.FUN
                    | TokenType.VAR
                    | TokenType.VAR
                    | TokenType.FOR
                    | TokenType.IF
                    | TokenType.WHILE
                    | TokenType.PRINT
                    | TokenType.RETURN
                ):
                    return
            # We discard any expression, string or fluff
            self.advance()
