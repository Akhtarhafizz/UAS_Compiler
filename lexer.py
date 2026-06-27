from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List


Token = Dict[str, Any]


class Lexer:
    """Lexical analysis untuk subset bahasa:

    while ( kondisi ) { statement }

    Token yang didukung:
    - Keyword: while, if, goto (if/goto dikenali tapi tidak dipakai parser)
    - Ident: [a-zA-Z_][a-zA-Z0-9_]*
    - Number: bilangan bulat
    - Operator: + - * /
    - Relasional: < > <= >= == !=
    - Logika: && ||
    - Punctuation: ( ) { } ; =
    """

    def tokenize(self, text: str) -> List[Token]:
        tokens: List[Token] = []
        i = 0
        n = len(text)

        def add(kind: str, value: Any = None) -> None:
            tokens.append({"type": kind, "value": value})

        while i < n:
            ch = text[i]

            # whitespace
            if ch.isspace():
                i += 1
                continue

            # single-char punctuations & assignment
            if ch in "(){};=+-*/":
                if ch == '+':
                    add("PLUS", '+')
                elif ch == '-':
                    add("MINUS", '-')
                elif ch == '*':
                    add("MUL", '*')
                elif ch == '/':
                    add("DIV", '/')
                elif ch == '=':
                    add("ASSIGN", '=')
                elif ch == '(':
                    add("LPAREN", '(')
                elif ch == ')':
                    add("RPAREN", ')')
                elif ch == '{':
                    add("LBRACE", '{')
                elif ch == '}':
                    add("RBRACE", '}')
                elif ch == ';':
                    add("SEMICOLON", ';')
                i += 1
                continue

            # multi-char operators
            if text.startswith("<=", i):
                add("LE", '<=')
                i += 2
                continue
            if text.startswith(">=", i):
                add("GE", '>=')
                i += 2
                continue
            if text.startswith("==", i):
                add("EQ", '==')
                i += 2
                continue
            if text.startswith("!=", i):
                add("NE", '!=')
                i += 2
                continue
            if text.startswith("&&", i):
                add("AND", '&&')
                i += 2
                continue
            if text.startswith("||", i):
                add("OR", '||')
                i += 2
                continue
            if text.startswith("<", i):
                add("LT", '<')
                i += 1
                continue
            if text.startswith(">", i):
                add("GT", '>')
                i += 1
                continue

            # identifiers / keywords
            if ch.isalpha() or ch == '_':
                j = i
                while j < n and (text[j].isalnum() or text[j] == '_'):
                    j += 1
                word = text[i:j]

                if word == 'while':
                    add('WHILE', word)
                elif word == 'if':
                    add('IF', word)
                elif word == 'goto':
                    add('GOTO', word)
                else:
                    add('IDENT', word)

                i = j
                continue

            # numbers
            if ch.isdigit():
                j = i
                while j < n and text[j].isdigit():
                    j += 1
                num = text[i:j]
                add('NUMBER', int(num))
                i = j
                continue

            raise SyntaxError(f"Karakter tidak dikenali pada posisi {i}: {ch!r}")

        add("EOF", None)
        return tokens

