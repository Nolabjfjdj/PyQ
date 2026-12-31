from dataclasses import dataclass


class Node:
    pass


@dataclass
class Program(Node):
    statements: list
    line: int | None = None


@dataclass
class StringLiteral(Node):
    value: str
    line: int | None = None


@dataclass
class BytesLiteral(Node):
    value: bytes
    line: int | None = None


@dataclass
class FormattedString(Node):
    parts: list
    line: int | None = None


@dataclass
class NumberLiteral(Node):
    value: int | float
    line: int | None = None


@dataclass
class BooleanLiteral(Node):
    value: bool
    line: int | None = None


@dataclass
class NullLiteral(Node):
    line: int | None = None


@dataclass
class Identifier(Node):
    name: str
    line: int | None = None


@dataclass
class ListLiteral(Node):
    elements: list
    line: int | None = None

@dataclass
class TupleLiteral(Node):
    elements: list
    line: int | None = None


@dataclass
class DisplayExpansion(Node):
    value: Node
    line: int | None = None


@dataclass
class MappingExpansion(Node):
    value: Node
    line: int | None = None


@dataclass
class ListComprehension(Node):
    element: Node
    variable: str
    iterable: Node
    condition: Node | None = None
    line: int | None = None
    clauses: list | None = None


@dataclass
class DictLiteral(Node):
    entries: list
    line: int | None = None

@dataclass
class DictComprehension(Node):
    key: Node
    value: Node
    variable: str
    iterable: Node
    condition: Node | None = None
    line: int | None = None
    clauses: list | None = None


@dataclass
class SetLiteral(Node):
    elements: list
    line: int | None = None


@dataclass
class SetComprehension(Node):
    element: Node
    variable: str
    iterable: Node
    condition: Node | None = None
    line: int | None = None
    clauses: list | None = None


@dataclass
class IndexAccess(Node):
    target: Node
    index: Node
    line: int | None = None


@dataclass
class MethodCall(Node):
    target: Node
    name: str
    arguments: list
    line: int | None = None


@dataclass
class SliceAccess(Node):
    target: Node
    start: Node | None = None
    end: Node | None = None
    step: Node | None = None
    line: int | None = None


@dataclass
class ImportStatement(Node):
    path: Node
    line: int | None = None


@dataclass
class NamedArgument(Node):
    name: str
    value: Node
    line: int | None = None


@dataclass
class ArgumentExpansion(Node):
    value: Node
    kind: str
    line: int | None = None


@dataclass
class FunctionCall(Node):
    name: str
    arguments: list
    line: int | None = None


@dataclass
class VariableAssignment(Node):
    name: str
    value: Node
    line: int | None = None


@dataclass
class ChainedAssignment(Node):
    names: list
    value: Node
    line: int | None = None


@dataclass
class StarredTarget(Node):
    target: object


@dataclass
class UnpackAssignment(Node):
    targets: list
    value: Node
    line: int | None = None


@dataclass
class CompoundAssignment(Node):
    name: str
    operator: str
    value: Node
    line: int | None = None


@dataclass
class IndexAssignment(Node):
    target: Node
    index: Node
    value: Node
    line: int | None = None


@dataclass
class IndexCompoundAssignment(Node):
    target: Node
    index: Node
    operator: str
    value: Node
    line: int | None = None


@dataclass
class FunctionDefinition(Node):
    name: str
    parameters: list
    body: list
    is_static: bool = False
    is_property: bool = False
    is_classmethod: bool = False
    property_name: str | None = None
    line: int | None = None
    signature: dict | None = None


@dataclass
class ReturnStatement(Node):
    value: Node | None
    line: int | None = None


@dataclass
class RaiseStatement(Node):
    value: Node
    line: int | None = None


@dataclass
class BinaryOperation(Node):
    left: Node
    operator: str
    right: Node
    line: int | None = None


@dataclass
class Comparison(Node):
    left: Node
    operator: str
    right: Node
    line: int | None = None


@dataclass
class ComparisonChain(Node):
    operands: list
    operators: list
    line: int | None = None


@dataclass
class LogicalOperation(Node):
    left: Node
    operator: str
    right: Node
    line: int | None = None


@dataclass
class ConditionalExpression(Node):
    value_if_true: Node
    condition: Node
    value_if_false: Node
    line: int | None = None


@dataclass
class UnaryOperation(Node):
    operator: str
    operand: Node
    line: int | None = None


@dataclass
class IfStatement(Node):
    condition: Node
    body: list
    else_body: list | None = None
    line: int | None = None


@dataclass
class WhileStatement(Node):
    condition: Node
    body: list
    else_body: list | None = None
    line: int | None = None


@dataclass
class ForStatement(Node):
    variable: str
    iterable: Node
    body: list
    else_body: list | None = None
    line: int | None = None


@dataclass
class BreakStatement(Node):
    line: int | None = None


@dataclass
class ContinueStatement(Node):
    line: int | None = None

@dataclass
class TryStatement(Node):
    body: list
    except_body: list | None = None
    except_name: str | None = None
    finally_body: list | None = None
    line: int | None = None



@dataclass
class LambdaExpression(Node):
    parameters: list
    body: Node
    line: int | None = None


@dataclass
class ClassDefinition(Node):
    name: str
    base: Node | None
    body: list
    line: int | None = None


@dataclass
class AttributeAccess(Node):
    target: Node
    name: str
    line: int | None = None


@dataclass
class AttributeAssignment(Node):
    target: Node
    name: str
    value: Node
    line: int | None = None
