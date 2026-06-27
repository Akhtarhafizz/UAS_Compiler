from __future__ import annotations

from typing import Any, Dict, List


AST = Dict[str, Any]


class TACGenerator:
    """Generate Three-Address Code (TAC) berbasis label dan goto."""

    def __init__(self):
        self.label_count = 0
        self.temp_count = 0

    def new_label(self, prefix: str = "L") -> str:
        self.label_count += 1
        return f"{prefix}{self.label_count}"

    def new_temp(self) -> str:
        self.temp_count += 1
        return f"t{self.temp_count}"

    def generate(self, ast: AST) -> str:
        if ast["type"] != 'While':
            raise ValueError("AST yang diberikan bukan While")

        begin_label = self.new_label('WHILE_BEGIN_')
        body_label = self.new_label('WHILE_BODY_')
        end_label = self.new_label('WHILE_END_')

        code: List[str] = []
        code.append(f"{begin_label}:")
        self._emit_conditional_goto(ast["condition"], body_label, end_label, code)
        code.append(f"{body_label}:")
        for stmt in ast["body"]:
            self._emit_stmt(stmt, code)
        code.append(f"goto {begin_label}")
        code.append(f"{end_label}:")
        return "\n".join(code)

    def _emit_stmt(self, stmt: AST, code: List[str]) -> None:
        if stmt["type"] != 'Assign':
            raise ValueError("Statement tidak didukung")
        target = stmt['target']
        val = self._emit_expr(stmt['expr'], code)
        code.append(f"{target} = {val}")

    def _emit_expr(self, expr: AST, code: List[str]) -> str:
        t = expr['type']
        if t == 'Num':
            return str(expr['value'])
        if t == 'Var':
            return expr['name']
        if t == 'BinOp':
            left = self._emit_expr(expr['left'], code)
            right = self._emit_expr(expr['right'], code)
            temp = self.new_temp()
            code.append(f"{temp} = {left} {expr['op']} {right}")
            return temp
        raise ValueError(f"Expr node tidak dikenal: {t}")

    def _emit_conditional_goto(self, cond: AST, true_label: str, false_label: str, code: List[str]) -> None:

        if cond['type'] == 'RelOp':
            left = self._emit_expr(cond['left'], code)
            right = self._emit_expr(cond['right'], code)
            code.append(f"if {left} {cond['op']} {right} goto {true_label}")
            code.append(f"goto {false_label}")
            return

        if cond['type'] == 'BoolOp':
            op = cond['op']
            if op == '&&':
                mid_label = self.new_label('AND_RIGHT_')
                self._emit_conditional_goto(cond['left'], mid_label, false_label, code)
                code.append(f"{mid_label}:")
                self._emit_conditional_goto(cond['right'], true_label, false_label, code)
                return

            if op == '||':
                mid_label = self.new_label('OR_RIGHT_')
                self._emit_conditional_goto(cond['left'], true_label, mid_label, code)
                code.append(f"{mid_label}:")
                self._emit_conditional_goto(cond['right'], true_label, false_label, code)
                return

        raise ValueError("Kondisi tidak didukung")

