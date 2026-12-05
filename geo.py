import sys
from compiler.lexer import lex
from compiler.parser import Parser, print_statement


def compile_file(gnx_file):
    with open(gnx_file, "r") as f:
        source = f.read()

    lexer_output = lex(source)

    parser = Parser(lexer_output)

    program = parser.parse_program()
    print_statement(program)


if __name__ == "__main__":
    try:
        gnx_file = sys.argv[1]
        compile_file(gnx_file)
    except IndexError:
        print("GEONEX: no file to compile given")
        sys.exit(1)
    except FileNotFoundError:
        print(f"GEONEX: file '{sys.argv[1]}' not found")
        sys.exit(1)
    except SyntaxError as error:
        print(f"Syntax error: {error}")
        sys.exit(1)
