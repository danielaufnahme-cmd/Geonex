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

