try:
    from compiler.ast_nodes import (
        Assignment,
        BinaryOp,
        For,
        FunctionCall,
        FunctionDef,
        Identifier,
        If,
        Increment,
        Literal,
        Print,
        Program,
        Return,
        UnaryOp,
        VariableDeclaration,
        While,
    )
except ImportError:
    from ast_nodes import (
        Assignment,
        BinaryOp,
        For,
        FunctionCall,
        FunctionDef,
        Identifier,
        If,
        Increment,
        Literal,
        Print,
        Program,
        Return,
        UnaryOp,
        VariableDeclaration,
        While,
    )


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
        self.global_variables = {}
        self.local_variables = None

    def current_token(self):
        return self.tokens[self.position]

    def peek(self, offset=1):
        index = min(self.position + offset, len(self.tokens) - 1)
        return self.tokens[index]

    def advance(self):
        if self.position < len(self.tokens) - 1:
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

    def variable_exists(self, name):
        if self.local_variables is not None and name in self.local_variables:
            return True
        if name in self.global_variables:
            return True
        return False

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
                if isinstance(argument, Literal):
                    actual_type = literal_to_type[argument.type]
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
        return FunctionCall(name, arguments, line=token.line, column=token.column)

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
        if self.current_function_return_type == "VOID_TYPE":
            if self.current_token().type in ["SEMICOLON", "RBRACE", "EOF"]:
                self.expect("SEMICOLON")
                return Return(None, line=return_token.line, column=return_token.column)
            raise SyntaxError(
                f"A void function cannot return a value "
                f"at line {return_token.line}, column {return_token.column}"
            )
        value = None
        if self.current_token().type != "SEMICOLON":
            value = self.parse_expression()
        if value is None:
            raise SyntaxError(
                f"A non-void function must return a value "
                f"at line {return_token.line}, column {return_token.column}"
            )
        self.expect("SEMICOLON")
        return Return(value, line=return_token.line, column=return_token.column)

    def parse_parameters(self):
        parameters = []
        seen_names = []
        if self.current_token().type not in type_tokens:
            return parameters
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
        seen_names.append(name_token.value)
        parameters.append({"type": type_token.type, "name": name_token.value})
        while self.current_token().type == "COMMA":
            self.expect("COMMA")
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
            if name_token.value in seen_names:
                raise SyntaxError(
                    f"Duplicate parameter '{name_token.value}' "
                    f"at line {name_token.line}, column {name_token.column}"
                )
            seen_names.append(name_token.value)
            parameters.append({"type": type_token.type, "name": name_token.value})
        return parameters

    def check_return_paths(self, body):
        for statement in body:
            if isinstance(statement, Return):
                return True
            elif isinstance(statement, If):
                if (
                    statement.else_body is not None
                    and self.check_return_paths(statement.body)
                    and self.check_return_paths(statement.else_body)
                ):
                    return True
        return False

    def parse_function(self):
        return_type_token = self.current_token()
        if self.local_variables is not None:
            raise SyntaxError(
                f"Nested functions are not allowed "
                f"at line {return_type_token.line}, column {return_type_token.column}"
            )
        self.expect(return_type_token.type)
        name_token = self.current_token()
        self.expect("IDENTIFIER")
        self.expect("LPAREN")
        parameters = self.parse_parameters()
        self.expect("RPAREN")
        if name_token.value in self.functions:
            raise SyntaxError(
                f"Function '{name_token.value}' is already defined "
                f"at line {name_token.line}, column {name_token.column}"
            )
        else:
            parameter_types = []
            for param in parameters:
                parameter_types.append(param["type"])
            self.functions[name_token.value] = parameter_types
        self.current_function_return_type = return_type_token.type
        self.local_variables = {}
        for param in parameters:
            self.local_variables[param["name"]] = param["type"]
        body = self.parse_block()
        self.local_variables = None
        self.current_function_return_type = None
        if return_type_token.type != "VOID_TYPE" and not self.check_return_paths(body):
            raise SyntaxError(
                f"Function '{name_token.value}' must return a value on all paths "
                f"at line {name_token.line}, column {name_token.column}"
            )
        return FunctionDef(
            return_type_token.type,
            name_token.value,
            parameters,
            body,
            line=return_type_token.line,
            column=return_type_token.column,
        )

    def parse_type_statement(self):
        if self.current_token().type == "GLOBAL":
            return self.parse_variable_declaration()
        name_token = self.peek(1)
        token = self.peek(2)
        if token.type == "EQUALS" or token.type == "SEMICOLON":
            return self.parse_variable_declaration()
        elif token.type == "LPAREN":
            return self.parse_function()
        elif name_token.type != "IDENTIFIER":
            raise SyntaxError(
                f"Expected IDENTIFIER, but got {name_token.type} "
                f"at line {name_token.line}, column {name_token.column}"
            )
        else:
            raise SyntaxError(
                f"Expected '=', ';', or '(' after '{name_token.value}', "
                f"but got {token.type} at line {token.line}, column {token.column}"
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
        if not self.variable_exists(name_token.value):
            raise SyntaxError(
                f"Variable '{name_token.value}' does not exist "
                f"at line {name_token.line}, column {name_token.column}"
            )
        operator_token = self.current_token()

        if operator_token.type in assignment_operators:
            self.expect(operator_token.type)
            value = self.parse_expression()
            if expect_semicolon:
                self.expect("SEMICOLON")
            return Assignment(
                name_token.value,
                operator_token.type,
                value,
                line=name_token.line,
                column=name_token.column,
            )

        if operator_token.type in increment_operators:
            self.expect(operator_token.type)
            if expect_semicolon:
                self.expect("SEMICOLON")
            return Increment(
                name_token.value,
                operator_token.type,
                line=name_token.line,
                column=name_token.column,
            )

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
        for_token = self.current_token()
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

        return For(
            init,
            condition,
            update,
            body,
            line=for_token.line,
            column=for_token.column,
        )

    def parse_while(self):
        while_token = self.current_token()
        self.expect("WHILE")
        self.expect("LPAREN")
        condition = self.parse_expression()
        self.expect("RPAREN")
        body = self.parse_block()

        return While(condition, body, line=while_token.line, column=while_token.column)

    def parse_if(self):
        if_token = self.current_token()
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

        return If(
            condition,
            body,
            else_body,
            line=if_token.line,
            column=if_token.column,
        )

    def parse_print(self):
        print_token = self.current_token()
        self.expect(print_token.type)
        self.expect("LPAREN")

        value = None
        if print_token.type == "PRINT" or self.current_token().type != "RPAREN":
            value = self.parse_expression()

        self.expect("RPAREN")
        self.expect("SEMICOLON")
        return Print(
            value,
            newline=print_token.type == "PRINTLN",
            line=print_token.line,
            column=print_token.column,
        )

    def parse_variable_declaration(self):
        start_token = self.current_token()
        if start_token.type == "GLOBAL":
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

        if is_global or self.local_variables is None:
            target_scope = self.global_variables
        else:
            target_scope = self.local_variables

        if name_token.value in target_scope:
            raise SyntaxError(
                f"Variable '{name_token.value}' is already declared "
                f"at line {name_token.line}, column {name_token.column}"
            )
        target_scope[name_token.value] = type_token.type

        return VariableDeclaration(
            type_token.type,
            name_token.value,
            value,
            is_global=is_global,
            line=start_token.line,
            column=start_token.column,
        )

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
                if not self.variable_exists(token.value):
                    raise SyntaxError(
                        f"Variable '{token.value}' does not exist "
                        f"at line {token.line}, column {token.column}"
                    )
                self.expect("IDENTIFIER")
                return Identifier(token.value, line=token.line, column=token.column)
        if token.type not in value_tokens:
            raise SyntaxError(
                f"Expected a value, but got {token.type} "
                f"at line {token.line}, column {token.column}"
            )
        self.expect(token.type)
        return Literal(token.value, token.type, line=token.line, column=token.column)

    def parse_unary(self):
        token = self.current_token()
        if token.type in unary_operators:
            self.expect(token.type)
            operand = self.parse_unary()
            return UnaryOp(token.type, operand, line=token.line, column=token.column)
        return self.parse_value()

    def parse_term(self):
        node = self.parse_unary()
        while self.current_token().type in higher_precedence_arithmetic_operators:
            operator_token = self.current_token()
            self.expect(operator_token.type)
            right = self.parse_unary()
            node = BinaryOp(
                node,
                operator_token.type,
                right,
                line=operator_token.line,
                column=operator_token.column,
            )
        return node

    def parse_additive(self):
        node = self.parse_term()
        while self.current_token().type in lower_precedence_arithmetic_operators:
            operator_token = self.current_token()
            self.expect(operator_token.type)
            right = self.parse_term()
            node = BinaryOp(
                node,
                operator_token.type,
                right,
                line=operator_token.line,
                column=operator_token.column,
            )
        return node

    def parse_comparison(self):
        node = self.parse_additive()
        while self.current_token().type in comparison_operators:
            operator_token = self.current_token()
            self.expect(operator_token.type)
            right = self.parse_additive()
            node = BinaryOp(
                node,
                operator_token.type,
                right,
                line=operator_token.line,
                column=operator_token.column,
            )
        return node

    def parse_and(self):
        node = self.parse_comparison()
        while self.current_token().type == "AND":
            operator_token = self.current_token()
            self.expect("AND")
            right = self.parse_comparison()
            node = BinaryOp(
                node,
                "AND",
                right,
                line=operator_token.line,
                column=operator_token.column,
            )
        return node

    def parse_or(self):
        node = self.parse_and()
        while self.current_token().type == "OR":
            operator_token = self.current_token()
            self.expect("OR")
            right = self.parse_and()
            node = BinaryOp(
                node,
                "OR",
                right,
                line=operator_token.line,
                column=operator_token.column,
            )
        return node

    def parse_expression(self):
        return self.parse_or()

    def parse_program(self):
        start_token = self.current_token()
        statements = []
        while self.current_token().type != "EOF":
            statements.append(self.parse_statement())
        self.check_function_calls()
        return Program(statements, line=start_token.line, column=start_token.column)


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
    if isinstance(node, Literal):
        return node.value

    if isinstance(node, Identifier):
        return node.name

    if isinstance(node, UnaryOp):
        operand = format_expression(node.operand)
        if isinstance(node.operand, BinaryOp):
            operand = f"({operand})"
        return f"{operator_symbols[node.operator]} {operand}"

    if isinstance(node, FunctionCall):
        formatted_arguments = []
        for argument in node.arguments:
            formatted_arguments.append(format_expression(argument))
        arguments_text = ", ".join(formatted_arguments)
        return f"{node.name}({arguments_text})"

    if isinstance(node, BinaryOp):
        left = format_expression(node.left)
        right = format_expression(node.right)
        if isinstance(node.left, BinaryOp):
            left = f"({left})"
        if isinstance(node.right, BinaryOp):
            right = f"({right})"
        return f"{left} {operator_symbols[node.operator]} {right}"

    raise ValueError(f"Unknown expression node: {node!r}")


def print_statement(statement, indent=0):
    padding = "    " * indent

    if isinstance(statement, Program):
        for inner in statement.statements:
            print_statement(inner, indent)
        return

    if isinstance(statement, FunctionDef):
        print(
            f"{padding}FunctionDef(return_type={statement.return_type!r}, "
            f"name={statement.name!r}, parameters={statement.parameters!r})"
        )
        for inner in statement.body:
            print_statement(inner, indent + 1)
        return

    if isinstance(statement, If):
        print(f"{padding}if {format_expression(statement.condition)}")
        for inner in statement.body:
            print_statement(inner, indent + 1)
        if statement.else_body is not None:
            print(f"{padding}else")
            for inner in statement.else_body:
                print_statement(inner, indent + 1)
        return

    if isinstance(statement, For):
        print(f"{padding}for {format_expression(statement.condition)}")
        print(f"{padding}  init:   ", end="")
        print_statement(statement.init)
        print(f"{padding}  update: ", end="")
        print_statement(statement.update)
        for inner in statement.body:
            print_statement(inner, indent + 1)
        return

    if isinstance(statement, While):
        print(f"{padding}while {format_expression(statement.condition)}")
        for inner in statement.body:
            print_statement(inner, indent + 1)
        return

    if isinstance(statement, VariableDeclaration):
        value = None
        if statement.value is not None:
            value = format_expression(statement.value)
        print(
            f"{padding}VariableDeclaration(type={statement.type!r}, "
            f"name={statement.name!r}, value={value!r}, "
            f"is_global={statement.is_global!r})"
        )
        return

    if isinstance(statement, Assignment):
        value = format_expression(statement.value)
        print(
            f"{padding}Assignment(name={statement.name!r}, "
            f"operator={statement.operator!r}, value={value!r})"
        )
        return

    if isinstance(statement, Increment):
        print(
            f"{padding}Increment(name={statement.name!r}, "
            f"operator={statement.operator!r})"
        )
        return

    if isinstance(statement, Print):
        value = None
        if statement.value is not None:
            value = format_expression(statement.value)
        print(f"{padding}Print(newline={statement.newline!r}, value={value!r})")
        return

    if isinstance(statement, Return):
        value = None
        if statement.value is not None:
            value = format_expression(statement.value)
        print(f"{padding}Return(value={value!r})")
        return

    if isinstance(statement, FunctionCall):
        formatted_arguments = [format_expression(a) for a in statement.arguments]
        print(
            f"{padding}FunctionCall(name={statement.name!r}, "
            f"arguments={formatted_arguments!r})"
        )
        return

    print(f"{padding}{statement!r}")


if __name__ == "__main__":
    from lexer import tokens

    parser = Parser(tokens)
    try:
        program = parser.parse_program()
        print_statement(program)
    except SyntaxError as error:
        print(f"Syntax error: {error}")
