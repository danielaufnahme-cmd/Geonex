from os import name
import token


expected = [
    "GLOBAL",
    "STRING_TYPE",
    "INT_TYPE",
    "FLOAT_TYPE",
    "BOOL_TYPE",
    "VOID_TYPE",
    "IF",
    "ELSE",
    "TRUE",
    "FALSE",
    "PRINT",
    "PRINTLN",
    "WHILE",
    "FOR",
    "RETURN",
    "PLUS",
    "MINUS",
    "STAR",
    "SLASH",
    "PERCENT",
    "LESS",
    "GREATER",
    "NOT",
    "EQUAL_EQUAL",
    "NOT_EQUAL",
    "LESS_EQUAL",
    "GREATER_EQUAL",
    "AND",
    "OR",
    "PLUS_EQUALS",
    "MINUS_EQUALS",
    "STAR_EQUALS",
    "SLASH_EQUALS",
    "PLUS_PLUS",
    "MINUS_MINUS",
    "LPAREN",
    "RPAREN",
    "LBRACE",
    "RBRACE",
    "LBRACKET",
    "RBRACKET",
    "COMMA",
    "DOT",
    "EQUALS",
    "SEMICOLON",
    "IDENTIFIER",
    "INTEGER",
    "FLOAT",
    "STRING",
    "EOF",
]

type_tokens = ["STRING_TYPE", "INT_TYPE", "FLOAT_TYPE", "BOOL_TYPE"]

literal_to_type = {
    "INTEGER": "INT_TYPE",
    "FLOAT": "FLOAT_TYPE",
    "STRING": "STRING_TYPE",
    "TRUE": "BOOL_TYPE",
    "FALSE": "BOOL_TYPE",
}

return_type_tokens = ["STRING_TYPE", "INT_TYPE", "FLOAT_TYPE", "BOOL_TYPE", "VOID_TYPE"]

value_tokens = ["INTEGER", "FLOAT", "STRING", "TRUE", "FALSE"]

print_tokens = ["PRINT", "PRINTLN"]

arithmetic_operators = ["PLUS", "MINUS", "STAR", "SLASH", "PERCENT"]

higher_precedence_arithmetic_operators = ["STAR", "SLASH", "PERCENT"]

lower_precedence_arithmetic_operators = ["PLUS", "MINUS"]

comparison_operators = [
    "LESS",
    "GREATER",
    "LESS_EQUAL",
    "GREATER_EQUAL",
    "EQUAL_EQUAL",
    "NOT_EQUAL",
]

unary_operators = ["NOT", "MINUS"]

assignment_operators = [
    "EQUALS",
    "PLUS_EQUALS",
    "MINUS_EQUALS",
    "STAR_EQUALS",
    "SLASH_EQUALS",
]

increment_operators = ["PLUS_PLUS", "MINUS_MINUS"]


class Parser:
    def __init__(self, lexer_tokens):
        self.tokens = lexer_tokens
        self.position = 0
        self.functions = {}
        self.calls = []
        self.current_function_return_type = None

    def current_token(self):
        return self.tokens[self.position]

    def peek(self, offset=1):
        index = min(self.position + offset, len(self.tokens) - 1)
        return self.tokens[index]

    def advance(self):
        self.position += 1
        return self.position

    def expect(self, expected_type):
        if self.current_token().type == expected_type:
            self.advance()
            token_expected = True
            return token_expected
        else:
            token = self.current_token()
            raise SyntaxError(
                f"Expected {expected_type}, but got {token.type} "
                f"at line {token.line}, column {token.column}"
            )

    def check_function_calls(self):
        for name, arguments, token in self.calls:
            if name not in self.functions:
                raise SyntaxError(
                    f"Function '{name}' is not defined "
                    f"at line {token.line}, column {token.column}"
                )
            parameter_types = self.functions[name]
            if len(arguments) != len(parameter_types):
                raise SyntaxError(
                    f"Function '{name}' expects {len(parameter_types)} "
                    f"argument(s), but got {len(arguments)} "
                    f"at line {token.line}, column {token.column}"
                )
            for argument, expected_type in zip(arguments, parameter_types):
                if argument["kind"] == "literal":
                    actual_type = literal_to_type[argument["type"]]
                    if actual_type != expected_type:
                        raise SyntaxError(
                            f"Function '{name}' expects {expected_type}, "
                            f"but got {actual_type} "
                            f"at line {token.line}, column {token.column}"
                        )

    def parse_function_call(self):
        token = self.current_token()
        name = token.value
        self.expect("IDENTIFIER")
        self.expect("LPAREN")
        arguments = self.parse_function_arguments()
        self.expect("RPAREN")
        self.calls.append((name, arguments, token))
        return {
            "kind": "function_call",
            "name": name,
            "arguments": arguments,
        }

    def parse_function_call_statement(self):
        call = self.parse_function_call()
        self.expect("SEMICOLON")
        return call

    def parse_function_arguments(self):
        arguments = []
        if self.current_token().type == "RPAREN":
            return arguments
        arguments.append(self.parse_expression())
        while self.current_token().type == "COMMA":
            self.expect("COMMA")
            arguments.append(self.parse_expression())
        return arguments

    def parse_return(self):
        return_token = self.current_token()
        self.expect("RETURN")
        if self.current_function_return_type is None:
            raise SyntaxError(
                f"'return' outside of a function "
                f"at line {return_token.line}, column {return_token.column}"
            )
        value = None
        if self.current_token().type != "SEMICOLON":
            value = self.parse_expression()
        if self.current_function_return_type == "VOID_TYPE" and value is not None:
            raise SyntaxError(
                f"A void function cannot return a value "
                f"at line {return_token.line}, column {return_token.column}"
            )
        if self.current_function_return_type != "VOID_TYPE" and value is None:
            raise SyntaxError(
                f"A non-void function must return a value "
                f"at line {return_token.line}, column {return_token.column}"
            )
        self.expect("SEMICOLON")
        return {
            "kind": "return",
            "value": value,
        }

    def parse_parameters(self):
        parameters = []
        if self.current_token().type not in type_tokens:
            return parameters
        type_token = self.current_token()
        if type_token.type in type_tokens:
            self.expect(type_token.type)
        else:
            raise SyntaxError(
                f"Expected a variable, but got {type_token.type} "
                f"at line {type_token.line}, column {type_token.column}"
            )
        name_token = self.current_token()
        self.expect("IDENTIFIER")
        parameters.append({"type": type_token.type, "name": name_token.value})
        while self.current_token().type == "COMMA":
            self.expect("COMMA")
            type_token = self.current_token()
            if type_token.type in type_tokens:
                self.expect(type_token.type)
            else:
                raise SyntaxError(
                    f"Expected a variable, but got {type_token.type} "
                    f"at line {type_token.line}, column {type_token.column}"
                )
            name_token = self.current_token()
            self.expect("IDENTIFIER")
            parameters.append({"type": type_token.type, "name": name_token.value})
        return parameters

    def check_return_paths(self, body):
        for statement in body:
            if statement["kind"] == "return":
                return True
            elif statement["kind"] == "if":
                if (
                    statement["else_body"] is not None
                    and self.check_return_paths(statement["body"])
                    and self.check_return_paths(statement["else_body"])
                ):
                    return True
        return False

    def parse_function(self):
        return_type_token = self.current_token()
        self.expect(return_type_token.type)
        name_token = self.current_token()
        self.expect("IDENTIFIER")
        self.expect("LPAREN")
        parameters = self.parse_parameters()
        self.expect("RPAREN")
        if name_token.value in self.functions:
            raise SyntaxError(
                f"Function {name_token.value} already exist"
                f", error at line {name_token.line}, column {name_token.column}"
            )
        else:
            parameter_types = []
            for param in parameters:
                parameter_types.append(param["type"])
            self.functions[name_token.value] = parameter_types
        self.current_function_return_type = return_type_token.type
        body = self.parse_block()
        self.current_function_return_type = None
        if return_type_token.type != "VOID_TYPE" and not self.check_return_paths(body):
            raise SyntaxError(
                f"Function '{name_token.value}' must return a value on all paths "
                f"at line {name_token.line}, column {name_token.column}"
            )
        return {
            "kind": "function",
            "return_type": return_type_token.type,
            "name": name_token.value,
            "parameters": parameters,
            "body": body,
        }

    def parse_type_statement(self):
        token = self.peek(2)
        if (
            token.type == "EQUALS"
            or token.type == "SEMICOLON"
            or self.current_token().type == "GLOBAL"
        ):
            return self.parse_variable_declaration()
        elif token.type == "LPAREN":
            return self.parse_function()
        else:
            raise SyntaxError(
                f"Expected '=' for a variable declaration or '(' for a function "
                f"after the identifier, but got {token.type} "
                f"at line {token.line}, column {token.column}"
            )

    def parse_functioncall_or_identifier(self):
        token = self.peek(1)
        if token.type == "LPAREN":
            return self.parse_function_call_statement()
        elif token.type in assignment_operators or token.type in increment_operators:
            return self.parse_assignment()
        else:
            raise SyntaxError(
                f"Expected an assignment operator or '(' after the identifier, "
                f"but got {token.type} at line {token.line}, column {token.column}"
            )

    def parse_statement(self):
        token = self.current_token()
        if token.type in return_type_tokens or token.type == "GLOBAL":
            return self.parse_type_statement()
        if token.type == "IDENTIFIER":
            return self.parse_functioncall_or_identifier()
        if token.type == "IF":
            return self.parse_if()
        if token.type == "FOR":
            return self.parse_for()
        if token.type == "WHILE":
            return self.parse_while()
        if token.type in print_tokens:
            return self.parse_print()
        if token.type == "RETURN":
            return self.parse_return()
        raise SyntaxError(
            f"Expected a statement, but got {token.type} "
            f"at line {token.line}, column {token.column}"
        )

    def parse_assignment(self, expect_semicolon=True):
        name_token = self.current_token()
        self.expect("IDENTIFIER")
        operator_token = self.current_token()

        if operator_token.type in assignment_operators:
            self.expect(operator_token.type)
            value = self.parse_expression()
            if expect_semicolon:
                self.expect("SEMICOLON")
            return {
                "kind": "assignment",
                "name": name_token.value,
                "operator": operator_token.value,
                "value": value,
            }

        if operator_token.type in increment_operators:
            self.expect(operator_token.type)
            if expect_semicolon:
                self.expect("SEMICOLON")
            return {
                "kind": "increment",
                "name": name_token.value,
                "operator": operator_token.value,
            }

        raise SyntaxError(
            f"Expected an assignment after '{name_token.value}', "
            f"but got {operator_token.type} "
            f"at line {operator_token.line}, column {operator_token.column}"
        )

    def parse_block(self):
        open_token = self.current_token()
        self.expect("LBRACE")
        statements = []
        while self.current_token().type != "RBRACE":
            if self.current_token().type == "EOF":
                raise SyntaxError(
                    f"Expected RBRACE to close the block opened "
                    f"at line {open_token.line}, column {open_token.column}"
                )
            statements.append(self.parse_statement())
        self.expect("RBRACE")
        return statements

    def parse_for(self):
        self.expect("FOR")
        self.expect("LPAREN")

        token = self.current_token()
        if token.type in type_tokens:
            init = self.parse_variable_declaration()
        elif token.type == "IDENTIFIER":
            init = self.parse_assignment()
        else:
            raise SyntaxError(
                f"Expected a declaration or assignment in for-loop, "
                f"but got {token.type} at line {token.line}, column {token.column}"
            )

        condition = self.parse_expression()
        self.expect("SEMICOLON")
        update = self.parse_assignment(expect_semicolon=False)
        self.expect("RPAREN")
        body = self.parse_block()

        return {
            "kind": "for",
            "init": init,
            "condition": condition,
            "update": update,
            "body": body,
        }

    def parse_while(self):
        self.expect("WHILE")
        self.expect("LPAREN")
        condition = self.parse_expression()
        self.expect("RPAREN")
        body = self.parse_block()

        return {"kind": "while", "condition": condition, "body": body}

    def parse_if(self):
        self.expect("IF")
        self.expect("LPAREN")
        condition = self.parse_expression()
        self.expect("RPAREN")
        body = self.parse_block()

        else_body = None
        if self.current_token().type == "ELSE":
            self.expect("ELSE")
            if self.current_token().type == "IF":
                else_body = [self.parse_if()]
            else:
                else_body = self.parse_block()

        return {
            "kind": "if",
            "condition": condition,
            "body": body,
            "else_body": else_body,
        }

    def parse_print(self):
        print_token = self.current_token()
        self.expect(print_token.type)
        self.expect("LPAREN")

        value = None
        if print_token.type == "PRINT" or self.current_token().type != "RPAREN":
            value = self.parse_expression()

        self.expect("RPAREN")
        self.expect("SEMICOLON")
        return {
            "kind": "print",
            "newline": print_token.type == "PRINTLN",
            "value": value,
        }

    def parse_variable_declaration(self):
        if self.current_token().type == "GLOBAL":
            self.expect("GLOBAL")
            is_global = True
        else:
            is_global = False

        type_token = self.current_token()
        if type_token.type in type_tokens:
            self.expect(type_token.type)
        else:
            raise SyntaxError(
                f"Expected a type, but got {type_token.type} "
                f"at line {type_token.line}, column {type_token.column}"
            )

        name_token = self.current_token()
        self.expect("IDENTIFIER")
        value = None
        if self.current_token().type == "EQUALS":
            self.expect("EQUALS")
            value = self.parse_expression()
        self.expect("SEMICOLON")

        return {
            "kind": "declaration",
            "type": type_token.type,
            "name": name_token.value,
            "value": value,
            "is_global": is_global,
        }

    def parse_value(self):
        token = self.current_token()
        if token.type == "LPAREN":
            self.expect("LPAREN")
            node = self.parse_expression()
            self.expect("RPAREN")
            return node
        if token.type == "IDENTIFIER":
            if self.peek(1).type == "LPAREN":
                return self.parse_function_call()
            else:
                self.expect("IDENTIFIER")
                return {"kind": "identifier", "name": token.value}
        if token.type not in value_tokens:
            raise SyntaxError(
                f"Expected a value, but got {token.type} "
                f"at line {token.line}, column {token.column}"
            )
        self.expect(token.type)
        return {"kind": "literal", "type": token.type, "value": token.value}

    def parse_unary(self):
        token = self.current_token()
        if token.type in unary_operators:
            self.expect(token.type)
            operand = self.parse_unary()
            return {"kind": "unary", "operator": token.type, "operand": operand}
        return self.parse_value()

    def parse_term(self):
        node = self.parse_unary()
        while self.current_token().type in higher_precedence_arithmetic_operators:
            operator = self.current_token().type
            self.expect(operator)
            right = self.parse_unary()
            node = {
                "kind": "binary",
                "operator": operator,
                "left": node,
                "right": right,
            }
        return node

    def parse_additive(self):
        node = self.parse_term()
        while self.current_token().type in lower_precedence_arithmetic_operators:
            operator = self.current_token().type
            self.expect(operator)
            right = self.parse_term()
            node = {
                "kind": "binary",
                "operator": operator,
                "left": node,
                "right": right,
            }
        return node

    def parse_comparison(self):
        node = self.parse_additive()
        while self.current_token().type in comparison_operators:
            operator = self.current_token().type
            self.expect(operator)
            right = self.parse_additive()
            node = {
                "kind": "binary",
                "operator": operator,
                "left": node,
                "right": right,
            }
        return node

    def parse_and(self):
        node = self.parse_comparison()
        while self.current_token().type == "AND":
            self.expect("AND")
            right = self.parse_comparison()
            node = {
                "kind": "binary",
                "operator": "AND",
                "left": node,
                "right": right,
            }
        return node

    def parse_or(self):
        node = self.parse_and()
        while self.current_token().type == "OR":
            self.expect("OR")
            right = self.parse_and()
            node = {
                "kind": "binary",
                "operator": "OR",
                "left": node,
                "right": right,
            }
        return node

    def parse_expression(self):
        return self.parse_or()


operator_symbols = {
    "PLUS": "+",
    "MINUS": "-",
    "STAR": "*",
    "SLASH": "/",
    "PERCENT": "%",
    "LESS": "<",
    "GREATER": ">",
    "LESS_EQUAL": "<=",
    "GREATER_EQUAL": ">=",
    "EQUAL_EQUAL": "==",
    "NOT_EQUAL": "!=",
    "AND": "AND",
    "OR": "OR",
    "NOT": "NOT",
}


def format_expression(node):
    if node["kind"] == "literal":
        return node["value"]

    if node["kind"] == "identifier":
        return node["name"]

    if node["kind"] == "unary":
        operand = format_expression(node["operand"])
        if node["operand"]["kind"] == "binary":
            operand = f"({operand})"
        return f"{operator_symbols[node['operator']]} {operand}"

    if node["kind"] == "function_call":
        formatted_arguments = []
        for argument in node["arguments"]:
            formatted_arguments.append(format_expression(argument))
        arguments_text = ", ".join(formatted_arguments)
        return f"{node['name']}({arguments_text})"

    left = format_expression(node["left"])
    right = format_expression(node["right"])
    if node["left"]["kind"] == "binary":
        left = f"({left})"
    if node["right"]["kind"] == "binary":
        right = f"({right})"
    return f"{left} {operator_symbols[node['operator']]} {right}"


def print_statement(statement, indent=0):
    padding = "    " * indent

    if statement["kind"] == "function":
        header = {key: value for key, value in statement.items() if key != "body"}
        print(f"{padding}{header}")
        for inner in statement["body"]:
            print_statement(inner, indent + 1)
        return

    if statement["kind"] == "if":
        print(f"{padding}if {format_expression(statement['condition'])}")
        for inner in statement["body"]:
            print_statement(inner, indent + 1)
        if statement["else_body"] is not None:
            print(f"{padding}else")
            for inner in statement["else_body"]:
                print_statement(inner, indent + 1)
        return

    if statement["kind"] == "for":
        print(f"{padding}for {format_expression(statement['condition'])}")
        print(f"{padding}  init:   ", end="")
        print_statement(statement["init"])
        print(f"{padding}  update: ", end="")
        print_statement(statement["update"])
        for inner in statement["body"]:
            print_statement(inner, indent + 1)
        return

    if statement["kind"] == "while":
        print(f"{padding}while {format_expression(statement['condition'])}")
        for inner in statement["body"]:
            print_statement(inner, indent + 1)
        return

    statement = dict(statement)
    if statement.get("value") is not None:
        statement["value"] = format_expression(statement["value"])
    if statement.get("arguments") is not None:
        statement["arguments"] = [format_expression(a) for a in statement["arguments"]]
    print(f"{padding}{statement}")


if __name__ == "__main__":
    from lexer import tokens

    parser = Parser(tokens)
    try:
        statements = []
        while parser.current_token().type != "EOF":
            statements.append(parser.parse_statement())
        parser.check_function_calls()
        for statement in statements:
            print_statement(statement)
    except SyntaxError as error:
        print(f"Syntax error: {error}")
