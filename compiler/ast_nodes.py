class ASTNode:
    def __init__(self, line=None, column=None):
        self.line = line
        self.column = column


class Literal(ASTNode):
    def __init__(self, value, type, line=None, column=None):
        super().__init__(line, column)
        self.value = value
        self.type = type

    def __repr__(self):
        return f"Literal(type={self.type!r}, value={self.value!r})"


class Identifier(ASTNode):
    def __init__(self, name, line=None, column=None):
        super().__init__(line, column)
        self.name = name

    def __repr__(self):
        return f"Identifier(name={self.name!r})"


class BinaryOp(ASTNode):
    def __init__(self, left, operator, right, line=None, column=None):
        super().__init__(line, column)
        self.left = left
        self.operator = operator
        self.right = right

    def __repr__(self):
        return f"BinaryOp(left={self.left!r}, operator={self.operator!r}, right={self.right!r})"


class UnaryOp(ASTNode):
    def __init__(self, operator, operand, line=None, column=None):
        super().__init__(line, column)
        self.operator = operator
        self.operand = operand

    def __repr__(self):
        return f"UnaryOp(operator={self.operator!r}, operand={self.operand!r})"


class FunctionCall(ASTNode):
    def __init__(self, name, arguments, line=None, column=None):
        super().__init__(line, column)
        self.name = name
        self.arguments = arguments

    def __repr__(self):
        return f"FunctionCall(name={self.name!r}, arguments={self.arguments!r})"


class VariableDeclaration(ASTNode):
    def __init__(self, type, name, value=None, is_global=False, line=None, column=None):
        super().__init__(line, column)
        self.type = type
        self.name = name
        self.value = value
        self.is_global = is_global

    def __repr__(self):
        return (
            f"VariableDeclaration(type={self.type!r}, name={self.name!r}, "
            f"value={self.value!r}, is_global={self.is_global!r})"
        )


class Assignment(ASTNode):
    def __init__(self, name, operator, value, line=None, column=None):
        super().__init__(line, column)
        self.name = name
        self.operator = operator
        self.value = value

    def __repr__(self):
        return (
            f"Assignment(name={self.name!r}, operator={self.operator!r}, "
            f"value={self.value!r})"
        )


class Increment(ASTNode):
    def __init__(self, name, operator, line=None, column=None):
        super().__init__(line, column)
        self.name = name
        self.operator = operator

    def __repr__(self):
        return f"Increment(name={self.name!r}, operator={self.operator!r})"


class Print(ASTNode):
    def __init__(self, value, newline=False, line=None, column=None):
        super().__init__(line, column)
        self.value = value
        self.newline = newline

    def __repr__(self):
        return f"Print(newline={self.newline!r}, value={self.value!r})"


class If(ASTNode):
    def __init__(self, condition, body, else_body=None, line=None, column=None):
        super().__init__(line, column)
        self.condition = condition
        self.body = body
        self.else_body = else_body

    def __repr__(self):
        return (
            f"If(condition={self.condition!r}, body={self.body!r}, "
            f"else_body={self.else_body!r})"
        )


class While(ASTNode):
    def __init__(self, condition, body, line=None, column=None):
        super().__init__(line, column)
        self.condition = condition
        self.body = body

    def __repr__(self):
        return f"While(condition={self.condition!r}, body={self.body!r})"


class For(ASTNode):
    def __init__(self, init, condition, update, body, line=None, column=None):
        super().__init__(line, column)
        self.init = init
        self.condition = condition
        self.update = update
        self.body = body

    def __repr__(self):
        return (
            f"For(init={self.init!r}, condition={self.condition!r}, "
            f"update={self.update!r}, body={self.body!r})"
        )


class FunctionDef(ASTNode):
    def __init__(self, return_type, name, parameters, body, line=None, column=None):
        super().__init__(line, column)
        self.return_type = return_type
        self.name = name
        self.parameters = parameters
        self.body = body

    def __repr__(self):
        return (
            f"FunctionDef(return_type={self.return_type!r}, name={self.name!r}, "
            f"parameters={self.parameters!r}, body={self.body!r})"
        )


class Return(ASTNode):
    def __init__(self, value=None, line=None, column=None):
        super().__init__(line, column)
        self.value = value

    def __repr__(self):
        return f"Return(value={self.value!r})"


class Program(ASTNode):
    def __init__(self, statements, line=None, column=None):
        super().__init__(line, column)
        self.statements = statements

    def __repr__(self):
        return f"Program(statements={self.statements!r})"

