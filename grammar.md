# Initial language grammar

```
expression     → literal
               | unary
               | binary
               | grouping ;

literal        → NUMBER | STRING | "true" | "false" | "nil" ;
grouping       → "(" expression ")" ;
unary          → ( "-" | "!" ) expression ;
binary         → expression operator expression ;
operator       → "==" | "!=" | "<" | "<=" | ">" | ">="
               | "+"  | "-"  | "*" | "/" ;
```

# Precedence rules (from higher to lower priority)

| Name        | Operators   | Associates |
| ----------- | ----------- | ---------- |
| Unary       | ! -         | Right      |
| Factor      | / *         | Left       |
| Term        | - +         | Left       |
| Comparison  | > >= < <=   | Left       |
| Equality    | == !=       | Left       |   

# Language grammar (for precedence levels)
We encode in the grammar the precendence rules.

* expression -> equality
* equality   -> comparison (("=="|"!=") comparison )*;
* comparison -> term ((">"|">="|"<"|"<=") term)  *;
* term -> factor (("+" | "-") factor ) *;
* factor -> unary (("/" | "*") unary ) *;
* unary -> ("!" | "-" ) unary | primary ;
* primary -> NUMBER | STRING | "true" | "false" | "nil" | "(" expression ")" ;

## Extended grammer (with comma, ternary and error production rules)

Comma is left associative, ternary is right associative and error production for binary
is mostly operations without left-hand, put inside primary to avoid refactor everything.
REPL mode can accept expression without semicolon and evaluate them and print their value


* program       -> declaration* EOF;
* repl          -> declaration* expression? EOF ;
* declaration   -> varDecl | statement;
* varDecl       -> "var" IDENTIFIER ( "=" expression )? ";" ;
* statement     -> exprStmt | forStmt | ifStmt | printStmt | whileStmt | breakStmt | block;
* breakStmt     -> "break" ";" ;
* forStmt       -> "for" "(" (varDecl | exprStmt | ";") expression? ";" expression? ")"  statement;
* whileStmt     -> "while" "(" expression ")" statement;
* ifStmt        -> "if" "(" expression ")" statement ( "else" statement)?;
* block         -> "{" declaration* "}";
* exprStmt      -> expression ";";
* printStmt     -> "print" expression ";";
* expression    -> comma;
* comma         -> assignment ("," assignment)*;
* assignment   -> IDENTIFIER "=" assignment
                | ternary
                | IDENTIFIER "=" // missing operand error ;
* ternary       -> logic_or ( "?" expression ":" ternary ) ?;
* logic_or      -> logic_and ( "or" logic_and)* ;
* logic_and     -> equality ( "and" equality)*;
* equality      -> comparison (("=="|"!=") comparison ) *;
* comparison    -> term ((">"|">="|"<"|"<=") term) *;
* term          -> factor (("+" | "-") factor ) *;
* factor        -> unary (("/" | "*") unary ) *;
* unary -> ("!" | "-" ) unary | primary ;
* primary -> NUMBER | STRING | IDENTIFIER | "true" | "false" | "nil" | "(" expression ")"
            // error production
            | "," assignment
            | "=" assignment
            | "?" expression ":" ternary
            | ("=="|"!=") comparison
            | (">"|">="|"<"|"<=") term
            | "+" factor
            | ("/" | "*") unary;
