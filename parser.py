from __future__ import annotations

from typing import Any, Dict, List, Optional, Sequence, Set


Token = Dict[str, Any]
AST = Dict[str, Any]


class Parser:
    """Syntax & Semantic analysis untuk subset while.

    Parser membangun AST (dictionary) dengan bentuk yang sama seperti implementasi awal:
    - While: {"type": "While", "condition": <cond>, "body": [<stmt>, ...]}
    - Assign: {"type": "Assign", "target": <ident>, "expr": <expr>}
    - BoolOp: {"type": "BoolOp", "op": "&&"|"||", "left": <>, "right": <>}
    - RelOp: {"type": "RelOp", "op": "<"|">"|"<=|>=|==|!=", "left": <expr>, "right": <expr>}
    - BinOp: {"type": "BinOp", "op": "+"|"-"|"*"|"/", "left": <expr>, "right": <expr>}
    - Var: {"type": "Var", "name": <ident>}
    - Num: {"type": "Num", "value": <int>}
    """

    def __init__(self, tokens: Sequence[Token]):
        self.tokens: Sequence[Token] = tokens
        self.current: int = 0

    def _peek(self) -> Token:
        return self.tokens[self.current]

    def _advance(self) -> Token:
        tok = self.tokens[self.current]
        self.current += 1
        return tok

    def _match(self, *types: str) -> Optional[Token]:
        if self._peek()["type"] in types:
            return self._advance()
        return None

    def _expect(self, t: str) -> Token:
        tok = self._match(t)
        if not tok:
            got = self._peek()["type"]
            raise SyntaxError(f"Expected {t} but got {got}")
        return tok

    def parse(self) -> AST:
        return self.parse_while_statement()

    def parse_while_statement(self) -> AST:
        self._expect('WHILE')
        self._expect('LPAREN')
        cond = self.parse_condition()
        self._expect('RPAREN')
        self._expect('LBRACE')
        stmts = self.parse_statement_list(stop_types={'RBRACE'})
        self._expect('RBRACE')

        return {
            "type": "While",
            "condition": cond,
            "body": stmts,
        }

    def parse_statement_list(self, stop_types: Set[str]) -> List[AST]:
        stmts: List[AST] = []
        while self._peek()["type"] not in stop_types:
            stmts.append(self.parse_assignment_statement())
        return stmts

    def parse_assignment_statement(self) -> AST:
        ident = self._expect('IDENT')['value']
        self._expect('ASSIGN')
        expr = self.parse_expr()
        self._expect('SEMICOLON')
        return {
            "type": "Assign",
            "target": ident,
            "expr": expr,
        }

    def parse_condition(self) -> AST:
        left = self.parse_relational_atom()
        while self._peek()["type"] in {'AND', 'OR'}:
            op_tok = self._advance()
            right = self.parse_relational_atom()
            left = {
                "type": "BoolOp",
                "op": op_tok['value'],
                "left": left,
                "right": right,
            }
        return left

    def parse_relational_atom(self) -> AST:
        left = self.parse_expr()
        op_tok = self._advance()
        rel_ops = {'LT', 'GT', 'LE', 'GE', 'EQ', 'NE'}
        if op_tok['type'] not in rel_ops:
            raise SyntaxError(f"Operator relasional tidak valid: {op_tok['value']!r}")
        right = self.parse_expr()
        return {
            "type": "RelOp",
            "op": op_tok['value'],
            "left": left,
            "right": right,
        }

    def parse_expr(self) -> AST:
        node = self.parse_term()
        while self._peek()["type"] in {'PLUS', 'MINUS'}:
            op = self._advance()['value']
            rhs = self.parse_term()
            node = {"type": "BinOp", "op": op, "left": node, "right": rhs}
        return node

    def parse_term(self) -> AST:
        node = self.parse_factor()
        while self._peek()["type"] in {'MUL', 'DIV'}:
            op = self._advance()['value']
            rhs = self.parse_factor()
            node = {"type": "BinOp", "op": op, "left": node, "right": rhs}
        return node

    def parse_factor(self) -> AST:
        if self._peek()["type"] == 'IDENT':
            return {"type": "Var", "name": self._advance()['value']}
        if self._peek()["type"] == 'NUMBER':
            return {"type": "Num", "value": self._advance()['value']}
        if self._match('LPAREN'):
            expr = self.parse_expr()
            self._expect('RPAREN')
            return expr

        got = self._peek()["type"]
        raise SyntaxError(f"Expected IDENT/NUMBER/'(' but got {got}")

