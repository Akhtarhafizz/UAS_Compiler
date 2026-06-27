from __future__ import annotations

from lexer import Lexer
from parser import Parser
from tac import TACGenerator


def main() -> None:
    
    source = """
while ( i < 3 ) {
    x = x + 1;
    i = i + 1;
}
""".strip()

    lexer = Lexer()
    tokens = lexer.tokenize(source)

    parser = Parser(tokens)
    ast = parser.parse()

    tac_gen = TACGenerator()
    tac = tac_gen.generate(ast)

    print("=== 1) Lexical Analysis: Tokens ===")
    for t in tokens:
        print(t)

    print("\n=== 2) Syntax & Semantic: AST ===")
    print(ast)

    print("\n=== 3) Generate TAC ===")
    print(tac)


if __name__ == "__main__":
    main()

