import json
import operator as py_operator
from datetime import date, datetime, timedelta
import math
import random
from pathlib import Path

from pyq.lexer import Lexer
from pyq.parser import Parser

from pyq.ast import (
    Program,
    LambdaExpression,
    ClassDefinition,
    AttributeAccess,
    AttributeAssignment,
    StringLiteral,
    BytesLiteral,
    FormattedString,
    NumberLiteral,
    BooleanLiteral,
    NullLiteral,
    Identifier,
    ListLiteral,
    TupleLiteral,
    DisplayExpansion,
    MappingExpansion,
    ListComprehension,
    DictLiteral,
    DictComprehension,
    SetLiteral,
    SetComprehension,
    IndexAccess,
    SliceAccess,
    MethodCall,
    FunctionCall,
    NamedArgument,
    ArgumentExpansion,
    ImportStatement,
    VariableAssignment,
    ChainedAssignment,
    StarredTarget,
    UnpackAssignment,
    CompoundAssignment,
    IndexAssignment,
    IndexCompoundAssignment,
    FunctionDefinition,
    ReturnStatement,
    RaiseStatement,
    BinaryOperation,
    Comparison,
    ComparisonChain,
    LogicalOperation,
    ConditionalExpression,
    UnaryOperation,
    IfStatement,
    WhileStatement,
    ForStatement,
    BreakStatement,
    ContinueStatement,
    TryStatement,
)


class PyQRuntimeError(Exception):
    def __init__(self, message, node=None):
        super().__init__(message)
        self.message = message
        self.node = node


class ReturnSignal(Exception):
    def __init__(self, value):
        self.value = value


class BreakSignal(Exception):
    pass


class ContinueSignal(Exception):
    pass


class Function:
    def __init__(self, name, parameters, body, closure, defaults, signature=None):
        self.name = name
        self.parameters = parameters
        self.body = body
        self.closure = closure
        self.defaults = defaults
        self.signature = signature or {
            "positional_only": [], "positional_or_keyword": list(parameters),
            "keyword_only": [], "vararg": None, "kwarg": None,
        }
        self.is_static = False
        self.is_property = False
        self.is_classmethod = False
        self.property_name = None


class ClassValue:
    def __init__(self, name, attributes, base=None):
        self.name = name
        self.attributes = attributes
        self.base = base

    def find_method(self, name):
        value, owner = self.find_method_owner(name)
        return value

    def find_method_owner(self, name):
        value = self.attributes.get(name)
        if isinstance(value, Function):
            return value, self
        if self.base:
            return self.base.find_method_owner(name)
        return None, None

    def find_attribute(self, name):
        if name in self.attributes:
            return self.attributes[name]
        if self.base:
            return self.base.find_attribute(name)
        raise KeyError(name)


class Instance:
    def __init__(self, class_value):
        self.class_value = class_value
        self.attributes = {}


class SuperProxy:
    def __init__(self, instance, class_value):
        self.instance = instance
        self.class_value = class_value


class PyQIterator:
    def __init__(self, iterable):
        self.iterator = iter(iterable)

    def __iter__(self):
        return self

    def __next__(self):
        return next(self.iterator)


class Environment:
    def __init__(self, parent=None):
        self.values = {}
        self.parent = parent

    def define(self, name, value):
        self.values[name] = value

    def get(self, name):
        if name in self.values:
            return self.values[name]

        if self.parent is not None:
            return self.parent.get(name)

        raise KeyError(name)

    def set(self, name, value):
        if name in self.values:
            self.values[name] = value
            return

        if self.parent is not None:
            try:
                self.parent.set(name, value)
                return
            except KeyError:
                pass

        self.values[name] = value


class Interpreter:
    def __init__(self, base_dir=None):
        self.environment = Environment()
        self.base_dir = Path(base_dir) if base_dir is not None else Path.cwd()
        self.imported_files = set()
        self.method_context = []

    def execute(self, node):
        method = getattr(
            self,
            f"execute_{type(node).__name__}",
            None
        )

        if method is None:
            raise PyQRuntimeError(
                f"Type de nœud non pris en charge : "
                f"{type(node).__name__}",
                node
            )

        return method(node)

    def execute_Program(self, node):
        result = None

        for statement in node.statements:
            result = self.execute(statement)

        return result

    def execute_LambdaExpression(self, node):
        function = Function(
            "<anonyme>",
            node.parameters,
            [ReturnStatement(node.body)],
            self.environment,
            []
        )
        return function

    def execute_StringLiteral(self, node):
        return node.value

    def execute_BytesLiteral(self, node):
        return node.value

    def execute_FormattedString(self, node):
        result = []
        for kind, value, conversion, format_spec in node.parts:
            if kind == "literal":
                result.append(value)
                continue
            formatted = self.execute(value)
            if conversion == "s":
                formatted = str(formatted)
            elif conversion == "r":
                formatted = repr(formatted)
            elif conversion == "a":
                formatted = ascii(formatted)
            try:
                result.append(format(formatted, format_spec or ""))
            except (TypeError, ValueError) as error:
                raise PyQRuntimeError("Format invalide dans une chaîne formatée", node) from error
        return "".join(result)

    def execute_NumberLiteral(self, node):
        return node.value

    def execute_BooleanLiteral(self, node):
        return node.value

    def execute_NullLiteral(self, node):
        return None

    def execute_AttributeAccess(self, node):
        target = self.execute(node.target)
        if isinstance(target, Instance):
            if node.name in target.attributes:
                return target.attributes[node.name]
            try:
                value = target.class_value.find_attribute(node.name)
                if isinstance(value, Function) and value.is_property:
                    return self.invoke_function(value, [target], node, method_owner=target.class_value.find_method_owner(node.name)[1], method_instance=target)
                return value
            except KeyError:
                raise PyQRuntimeError(f"Attribut inconnu : {node.name}", node)
        if isinstance(target, ClassValue):
            try:
                return target.find_attribute(node.name)
            except KeyError:
                raise PyQRuntimeError(f"Attribut de classe inconnu : {node.name}", node)
        raise PyQRuntimeError("Cette valeur ne possède pas d'attribut", node)

    def execute_AttributeAssignment(self, node):
        target = self.execute(node.target)
        value = self.execute(node.value)
        if isinstance(target, Instance):
            try:
                property_value = target.class_value.find_attribute(node.name)
            except KeyError:
                property_value = None
            if isinstance(property_value, Function) and property_value.is_property:
                setter, owner = target.class_value.find_method_owner("__set_" + node.name)
                if setter is None:
                    raise PyQRuntimeError(f"La propriété {node.name} est en lecture seule", node)
                self.invoke_function(setter, [target, value], node, method_owner=owner, method_instance=target)
                return value
            target.attributes[node.name] = value
            return value
        if isinstance(target, ClassValue):
            target.attributes[node.name] = value
            return value
        raise PyQRuntimeError("Un attribut ne peut être affecté que sur une instance ou une classe", node)
        return value

    def execute_ClassDefinition(self, node):
        base = self.execute(node.base) if node.base is not None else None
        if base is not None and not isinstance(base, ClassValue):
            raise PyQRuntimeError("La classe parente doit être une classe PyQ", node)
        previous = self.environment
        class_environment = Environment(previous)
        self.environment = class_environment
        try:
            for statement in node.body:
                self.execute(statement)
        finally:
            self.environment = previous
        self.environment.define(node.name, ClassValue(node.name, dict(class_environment.values), base))
        return None

    def execute_Identifier(self, node):
        try:
            return self.environment.get(node.name)

        except KeyError:
            raise PyQRuntimeError(
                f"Variable inconnue : {node.name}",
                node
            )

    def execute_ListLiteral(self, node):
        result = []
        for element in node.elements:
            if isinstance(element, DisplayExpansion):
                result.extend(self.evaluate_display_expansion(element, node, "liste"))
            else:
                result.append(self.execute(element))
        return result

    def execute_TupleLiteral(self, node):
        result = []
        for element in node.elements:
            if isinstance(element, DisplayExpansion):
                result.extend(self.evaluate_display_expansion(element, node, "tuple"))
            else:
                result.append(self.execute(element))
        return tuple(result)

    def evaluate_display_expansion(self, node, parent, kind):
        value = self.execute(node.value)
        try:
            return list(value)
        except TypeError as error:
            raise PyQRuntimeError(f"L'expansion étoilée d'un {kind} attend une valeur parcourable", parent) from error

    def execute_comprehension(self, node, emit, kind):
        clauses = node.clauses or [(node.variable, node.iterable, node.condition)]
        previous_environment = self.environment
        comprehension_environment = Environment(previous_environment)
        self.environment = comprehension_environment

        def bind_target(target, value):
            if isinstance(target, str):
                comprehension_environment.define(target, value)
            elif isinstance(target, list):
                self.assign_unpack_targets(target, value, node)
            else:
                raise PyQRuntimeError("Cible de compréhension invalide", node)

        def visit(index):
            target, iterable_node, condition = clauses[index]
            iterable = self.execute(iterable_node)
            try:
                values = iter(iterable)
            except TypeError as error:
                raise PyQRuntimeError(
                    f"La valeur utilisée dans une compréhension de {kind} n'est pas parcourable",
                    node,
                ) from error
            for value in values:
                bind_target(target, value)
                conditions = condition if isinstance(condition, list) else ([condition] if condition is not None else [])
                if any(not self.is_truthy(self.execute(test)) for test in conditions):
                    continue
                if index + 1 < len(clauses):
                    visit(index + 1)
                else:
                    emit()

        try:
            visit(0)
        finally:
            self.environment = previous_environment

    def execute_ListComprehension(self, node):
        result = []
        self.execute_comprehension(node, lambda: result.append(self.execute(node.element)), "liste")
        return result

    def execute_DictLiteral(self, node):
        result = {}

        for entry in node.entries:
            if isinstance(entry, MappingExpansion):
                mapping = self.execute(entry.value)
                if not isinstance(mapping, dict):
                    raise PyQRuntimeError("L'expansion '**' d'un dictionnaire attend un dictionnaire", entry)
                result.update(mapping)
                continue
            key_node, value_node = entry
            key = self.execute(key_node)
            value = self.execute(value_node)
            result[key] = value

        return result

    def execute_SetLiteral(self, node):
        result = set()
        for element_node in node.elements:
            values = self.evaluate_display_expansion(element_node, node, "ensemble") if isinstance(element_node, DisplayExpansion) else [self.execute(element_node)]
            for value in values:
                try:
                    result.add(value)
                except TypeError as error:
                    raise PyQRuntimeError(
                        "Un élément d'ensemble doit être immuable",
                        node
                    ) from error
        return result

    def execute_DictComprehension(self, node):
        result = {}
        def insert():
            key = self.execute(node.key)
            value = self.execute(node.value)
            try:
                result[key] = value
            except TypeError as error:
                raise PyQRuntimeError("La clé créée dans la compréhension de dictionnaire n'est pas valide", node) from error
        self.execute_comprehension(node, insert, "dictionnaire")
        return result

    def execute_SetComprehension(self, node):
        result = set()
        def insert():
            element = self.execute(node.element)
            try:
                result.add(element)
            except TypeError as error:
                raise PyQRuntimeError("Un élément de compréhension d'ensemble doit être immuable", node) from error
        self.execute_comprehension(node, insert, "ensemble")
        return result

    def execute_IndexAccess(self, node):
        target = self.execute(node.target)
        index = self.execute(node.index)

        try:
            return target[index]
        except (IndexError, KeyError, TypeError):
            if isinstance(target, str):
                if isinstance(index, int):
                    raise PyQRuntimeError(
                        f"Index de chaîne hors limites : {index}",
                        node
                    )
                raise PyQRuntimeError(
                    "Index de chaîne invalide",
                    node
                )

            if isinstance(target, list):
                if isinstance(index, int):
                    raise PyQRuntimeError(
                        f"Index de liste hors limites : {index}",
                        node
                    )
                raise PyQRuntimeError(
                    "Index de liste invalide",
                    node
                )

            if isinstance(target, tuple):
                if isinstance(index, int):
                    raise PyQRuntimeError(
                        f"Index de tuple hors limites : {index}",
                        node
                    )
                raise PyQRuntimeError(
                    "Index de tuple invalide",
                    node
                )

            if isinstance(target, dict):
                raise PyQRuntimeError(
                    f"Clé inexistante : {index}",
                    node
                )

            raise PyQRuntimeError(
                "Indexation impossible sur cette valeur",
                node
            )

    def execute_SliceAccess(self, node):
        target = self.execute(node.target)

        start = (
            self.execute(node.start)
            if node.start is not None
            else None
        )

        end = (
            self.execute(node.end)
            if node.end is not None
            else None
        )

        step = (
            self.execute(node.step)
            if node.step is not None
            else None
        )

        for name, value in (
            ("début", start),
            ("fin", end),
            ("pas", step),
        ):
            if value is not None and not isinstance(value, int):
                raise PyQRuntimeError(
                    f"L'indice de {name} doit être un entier",
                    node
                )

        if step == 0:
            raise PyQRuntimeError(
                "Le pas d'une tranche ne peut pas être zéro",
                node
            )

        if not isinstance(target, (str, bytes, list, tuple)):
            raise PyQRuntimeError(
                "La découpe est disponible uniquement pour les chaînes, les listes et les tuples",
                node
            )

        try:
            return target[slice(start, end, step)]

        except (TypeError, ValueError):
            raise PyQRuntimeError(
                "Découpe impossible avec ces indices",
                node
            )

    def evaluate_call_arguments(self, node):
        positional = []
        named = {}
        for argument in node.arguments:
            if isinstance(argument, ArgumentExpansion):
                value = self.execute(argument.value)
                if argument.kind == "positional":
                    try:
                        positional.extend(value)
                    except TypeError as error:
                        raise PyQRuntimeError("L'argument précédé de '*' doit être parcourable", node) from error
                else:
                    if not isinstance(value, dict):
                        raise PyQRuntimeError("L'argument précédé de '**' doit être un dictionnaire", node)
                    for key, item in value.items():
                        if not isinstance(key, str):
                            raise PyQRuntimeError("Les clés de '**' doivent être des chaînes", node)
                        if key in named:
                            raise PyQRuntimeError(f"Argument nommé fourni plusieurs fois : {key}", node)
                        named[key] = item
            elif isinstance(argument, NamedArgument):
                if argument.name in named:
                    raise PyQRuntimeError(f"Argument nommé fourni plusieurs fois : {argument.name}", node)
                named[argument.name] = self.execute(argument.value)
            else:
                positional.append(self.execute(argument))
        return positional, named

    def execute_MethodCall(self, node):
        target = self.execute(node.target)
        arguments, named_arguments = self.evaluate_call_arguments(node)

        if isinstance(target, Instance):
            function, owner = target.class_value.find_method_owner(node.name)
            if function is None:
                raise PyQRuntimeError(f"Méthode inconnue : {node.name}", node)
            if function.is_static:
                return self.invoke_function(function, arguments, node, named_arguments)
            if function.is_classmethod:
                return self.invoke_function(function, [target.class_value] + arguments, node, named_arguments)
            return self.invoke_function(function, [target] + arguments, node, named_arguments, method_owner=owner, method_instance=target)

        if isinstance(target, ClassValue):
            function, owner = target.find_method_owner(node.name)
            if function is None:
                raise PyQRuntimeError(f"Méthode inconnue : {node.name}", node)
            if function.is_static:
                return self.invoke_function(function, arguments, node, named_arguments)
            if function.is_classmethod:
                return self.invoke_function(function, [target] + arguments, node, named_arguments)
            raise PyQRuntimeError(f"La méthode {node.name} doit être appelée depuis une instance", node)

        if isinstance(target, SuperProxy):
            function, owner = target.class_value.find_method_owner(node.name)
            if function is None:
                raise PyQRuntimeError(f"Méthode parente inconnue : {node.name}", node)
            return self.invoke_function(function, [target.instance] + arguments, node, named_arguments, method_owner=owner, method_instance=target.instance)

        if isinstance(target, list):
            if node.name == "taille":
                if len(arguments) != 0:
                    raise PyQRuntimeError(
                        "taille() n'attend aucun argument",
                        node
                    )

                return len(target)

            if node.name == "ajouter":
                if len(arguments) != 1:
                    raise PyQRuntimeError(
                        "ajouter() attend exactement un argument",
                        node
                    )

                target.append(arguments[0])
                return None

            if node.name == "retirer":
                if len(arguments) != 1:
                    raise PyQRuntimeError(
                        "retirer() attend exactement un argument",
                        node
                    )

                try:
                    target.remove(arguments[0])

                except ValueError:
                    raise PyQRuntimeError(
                        "Élément introuvable dans la liste",
                        node
                    )

                return None

        if isinstance(target, list):
            if node.name == "vider":
                if arguments:
                    raise PyQRuntimeError("vider() n'attend aucun argument", node)
                target.clear()
                return None
            if node.name == "copier":
                if arguments:
                    raise PyQRuntimeError("copier() n'attend aucun argument", node)
                return target.copy()
            if node.name == "inverser":
                if arguments:
                    raise PyQRuntimeError("inverser() n'attend aucun argument", node)
                target.reverse()
                return None
            if node.name == "trier":
                if len(arguments) > 1:
                    raise PyQRuntimeError("trier() attend zéro ou un argument", node)
                try:
                    target.sort(reverse=bool(arguments[0]) if arguments else False)
                except TypeError as error:
                    raise PyQRuntimeError("Les éléments de la liste ne peuvent pas être triés ensemble", node) from error
                return None
            if node.name == "compter":
                if len(arguments) != 1:
                    raise PyQRuntimeError("compter() attend exactement un argument", node)
                return target.count(arguments[0])
            if node.name == "position":
                if len(arguments) != 1:
                    raise PyQRuntimeError("position() attend exactement un argument", node)
                try:
                    return target.index(arguments[0])
                except ValueError as error:
                    raise PyQRuntimeError("Élément introuvable dans la liste", node) from error
            if node.name == "inserer":
                if len(arguments) != 2 or not isinstance(arguments[0], int) or isinstance(arguments[0], bool):
                    raise PyQRuntimeError("inserer() attend un index entier et une valeur", node)
                target.insert(arguments[0], arguments[1])
                return None
            if node.name == "ajouter_tout":
                if len(arguments) != 1:
                    raise PyQRuntimeError("ajouter_tout() attend exactement un argument", node)
                try:
                    target.extend(arguments[0])
                except TypeError as error:
                    raise PyQRuntimeError("ajouter_tout() attend une valeur parcourable", node) from error
                return None
            if node.name == "retirer_dernier":
                if arguments:
                    raise PyQRuntimeError("retirer_dernier() n'attend aucun argument", node)
                if not target:
                    raise PyQRuntimeError("Impossible de retirer un élément d'une liste vide", node)
                return target.pop()

        if isinstance(target, dict):
            if node.name == "taille":
                if arguments:
                    raise PyQRuntimeError("taille() n'attend aucun argument", node)
                return len(target)
            if node.name == "cles":
                if arguments:
                    raise PyQRuntimeError("cles() n'attend aucun argument", node)
                return list(target.keys())
            if node.name == "valeurs":
                if arguments:
                    raise PyQRuntimeError("valeurs() n'attend aucun argument", node)
                return list(target.values())
            if node.name == "elements":
                if arguments:
                    raise PyQRuntimeError("elements() n'attend aucun argument", node)
                return [tuple(item) for item in target.items()]
            if node.name == "obtenir":
                if len(arguments) not in (1, 2):
                    raise PyQRuntimeError("obtenir() attend une clé et éventuellement une valeur par défaut", node)
                try:
                    return target.get(*arguments)
                except TypeError as error:
                    raise PyQRuntimeError("obtenir() attend une clé valide", node) from error
            if node.name == "contient":
                if len(arguments) != 1:
                    raise PyQRuntimeError("contient() attend exactement un argument", node)
                try:
                    return arguments[0] in target
                except TypeError as error:
                    raise PyQRuntimeError("La clé à vérifier n'est pas valide", node) from error
            if node.name == "supprimer":
                if len(arguments) != 1:
                    raise PyQRuntimeError("supprimer() attend exactement une clé", node)
                try:
                    if arguments[0] not in target:
                        raise PyQRuntimeError(f"Clé inexistante : {arguments[0]}", node)
                    del target[arguments[0]]
                except TypeError as error:
                    raise PyQRuntimeError("La clé à supprimer n'est pas valide", node) from error
                return None
            if node.name == "fusionner":
                if len(arguments) != 1 or not isinstance(arguments[0], dict):
                    raise PyQRuntimeError("fusionner() attend un dictionnaire", node)
                target.update(arguments[0])
                return None
            if node.name == "vider":
                if arguments:
                    raise PyQRuntimeError("vider() n'attend aucun argument", node)
                target.clear()
                return None
            if node.name == "copier":
                if arguments:
                    raise PyQRuntimeError("copier() n'attend aucun argument", node)
                return target.copy()

        if isinstance(target, tuple):
            if node.name == "taille":
                if arguments:
                    raise PyQRuntimeError("taille() n'attend aucun argument", node)
                return len(target)
            if node.name == "contient":
                if len(arguments) != 1:
                    raise PyQRuntimeError("contient() attend exactement un argument", node)
                return arguments[0] in target
            if node.name == "compter":
                if len(arguments) != 1:
                    raise PyQRuntimeError("compter() attend exactement un argument", node)
                return target.count(arguments[0])
            if node.name == "position":
                if len(arguments) != 1:
                    raise PyQRuntimeError("position() attend exactement un argument", node)
                try:
                    return target.index(arguments[0])
                except ValueError as error:
                    raise PyQRuntimeError("Élément introuvable dans le tuple", node) from error
            if node.name == "inverser":
                if arguments:
                    raise PyQRuntimeError("inverser() n'attend aucun argument", node)
                return target[::-1]

        if isinstance(target, set):
            if node.name == "taille":
                if arguments:
                    raise PyQRuntimeError("taille() n'attend aucun argument", node)
                return len(target)
            if node.name == "ajouter":
                if len(arguments) != 1:
                    raise PyQRuntimeError("ajouter() attend exactement un argument", node)
                try:
                    target.add(arguments[0])
                except TypeError as error:
                    raise PyQRuntimeError("Un ensemble ne peut contenir que des valeurs non modifiables", node) from error
                return None
            if node.name == "retirer":
                if len(arguments) != 1:
                    raise PyQRuntimeError("retirer() attend exactement un argument", node)
                try:
                    if arguments[0] not in target:
                        raise PyQRuntimeError("Élément introuvable dans l'ensemble", node)
                    target.remove(arguments[0])
                except TypeError as error:
                    raise PyQRuntimeError("L'élément à retirer n'est pas valide", node) from error
                return None
            if node.name == "contient":
                if len(arguments) != 1:
                    raise PyQRuntimeError("contient() attend exactement un argument", node)
                try:
                    return arguments[0] in target
                except TypeError as error:
                    raise PyQRuntimeError("L'élément à vérifier n'est pas valide", node) from error
            if node.name in ("union", "intersection", "difference"):
                if len(arguments) != 1 or not isinstance(arguments[0], set):
                    raise PyQRuntimeError(f"{node.name}() attend un ensemble", node)
                if node.name == "union":
                    return target | arguments[0]
                if node.name == "intersection":
                    return target & arguments[0]
                return target - arguments[0]

        if isinstance(target, str):
            if node.name == "taille":
                if len(arguments) != 0:
                    raise PyQRuntimeError(
                        "taille() n'attend aucun argument",
                        node
                    )

                return len(target)

            if node.name == "contient":
                if len(arguments) != 1:
                    raise PyQRuntimeError(
                        "contient() attend exactement un argument",
                        node
                    )

                return arguments[0] in target

            if node.name == "commence_par":
                if len(arguments) != 1:
                    raise PyQRuntimeError(
                        "commence_par() attend exactement un argument",
                        node
                    )

                return target.startswith(arguments[0])

            if node.name == "finit_par":
                if len(arguments) != 1:
                    raise PyQRuntimeError(
                        "finit_par() attend exactement un argument",
                        node
                    )

                return target.endswith(arguments[0])

            if node.name == "majuscule":
                if len(arguments) != 0:
                    raise PyQRuntimeError(
                        "majuscule() n'attend aucun argument",
                        node
                    )

                return target.upper()

            if node.name == "minuscule":
                if len(arguments) != 0:
                    raise PyQRuntimeError(
                        "minuscule() n'attend aucun argument",
                        node
                    )

                return target.lower()

            if node.name == "titre":
                if len(arguments) != 0:
                    raise PyQRuntimeError(
                        "titre() n'attend aucun argument",
                        node
                    )

                return target.title()

            if node.name == "inverser":
                if len(arguments) != 0:
                    raise PyQRuntimeError(
                        "inverser() n'attend aucun argument",
                        node
                    )

                return target[::-1]

            if node.name == "repetitions":
                if len(arguments) != 1:
                    raise PyQRuntimeError(
                        "repetitions() attend exactement un argument",
                        node
                    )

                if not isinstance(arguments[0], int):
                    raise PyQRuntimeError(
                        "repetitions() attend un entier",
                        node
                    )

                if arguments[0] < 0:
                    raise PyQRuntimeError(
                        "repetitions() attend un entier positif ou nul",
                        node
                    )

                return target * arguments[0]

            if node.name == "remplacer":
                if len(arguments) not in (2, 3):
                    raise PyQRuntimeError(
                        "remplacer() attend deux ou trois arguments",
                        node
                    )
                if not all(isinstance(value, str) for value in arguments[:2]):
                    raise PyQRuntimeError("remplacer() attend deux chaînes de caractères", node)
                if len(arguments) == 3 and (
                    not isinstance(arguments[2], int) or isinstance(arguments[2], bool)
                ):
                    raise PyQRuntimeError("Le troisième argument de remplacer() doit être un entier", node)
                return target.replace(*arguments)

            if node.name == "separer":
                if len(arguments) > 2:
                    raise PyQRuntimeError("separer() attend zéro, un ou deux arguments", node)
                if len(arguments) == 2 and (
                    not isinstance(arguments[1], int) or isinstance(arguments[1], bool)
                ):
                    raise PyQRuntimeError("Le nombre maximal de séparations doit être un entier", node)
                try:
                    return target.split(*arguments)
                except TypeError as error:
                    raise PyQRuntimeError("Le séparateur doit être une chaîne ou nul", node) from error

            if node.name == "joindre":
                if len(arguments) != 1:
                    raise PyQRuntimeError(
                        "joindre() attend exactement un argument",
                        node
                    )

                if not isinstance(arguments[0], list):
                    raise PyQRuntimeError(
                        "joindre() attend une liste",
                        node
                    )

                if not all(
                    isinstance(item, str)
                    for item in arguments[0]
                ):
                    raise PyQRuntimeError(
                        "joindre() ne peut joindre que des chaînes",
                        node
                    )

                return target.join(arguments[0])

            if node.name == "rogner":
                if len(arguments) > 1:
                    raise PyQRuntimeError("rogner() attend zéro ou un argument", node)
                if arguments and not isinstance(arguments[0], str):
                    raise PyQRuntimeError("rogner() attend une chaîne", node)
                return target.strip(*arguments)

            if node.name in ("rogner_gauche", "rogner_droite"):
                if len(arguments) > 1:
                    raise PyQRuntimeError(f"{node.name}() attend zéro ou un argument", node)
                if arguments and not isinstance(arguments[0], str):
                    raise PyQRuntimeError(f"{node.name}() attend une chaîne", node)
                if node.name == "rogner_gauche":
                    return target.lstrip(*arguments)
                return target.rstrip(*arguments)

            if node.name == "remplir":
                if len(arguments) not in (1, 2):
                    raise PyQRuntimeError("remplir() attend une longueur et éventuellement un caractère", node)
                width = arguments[0]
                fill = arguments[1] if len(arguments) == 2 else " "
                if not isinstance(width, int) or isinstance(width, bool):
                    raise PyQRuntimeError("La longueur de remplir() doit être un entier", node)
                if not isinstance(fill, str) or len(fill) != 1:
                    raise PyQRuntimeError("Le caractère de remplissage doit contenir exactement un caractère", node)
                return target.ljust(width, fill)

            if node.name == "partitionner":
                if len(arguments) != 1 or not isinstance(arguments[0], str) or arguments[0] == "":
                    raise PyQRuntimeError("partitionner() attend un séparateur non vide", node)
                return target.partition(arguments[0])

            if node.name == "chercher":
                if len(arguments) != 1:
                    raise PyQRuntimeError(
                        "chercher() attend exactement un argument",
                        node
                    )

                return target.find(arguments[0])

            if node.name == "position":
                if len(arguments) != 1:
                    raise PyQRuntimeError(
                        "position() attend exactement un argument",
                        node
                    )

                position = target.find(arguments[0])

                if position == -1:
                    raise PyQRuntimeError(
                        f"Texte introuvable : {arguments[0]}",
                        node
                    )

                return position

            if node.name == "compter":
                if len(arguments) != 1:
                    raise PyQRuntimeError(
                        "compter() attend exactement un argument",
                        node
                    )

                return target.count(arguments[0])

            if node.name == "est_entier":
                if len(arguments) != 0:
                    raise PyQRuntimeError(
                        "est_entier() n'attend aucun argument",
                        node
                    )

                return target.isdigit()

            if node.name == "est_lettre":
                if len(arguments) != 0:
                    raise PyQRuntimeError(
                        "est_lettre() n'attend aucun argument",
                        node
                    )

                return target.isalpha()

            if node.name == "est_minuscule":
                if len(arguments) != 0:
                    raise PyQRuntimeError(
                        "est_minuscule() n'attend aucun argument",
                        node
                    )

                return target.islower()

            if node.name == "est_majuscule":
                if len(arguments) != 0:
                    raise PyQRuntimeError(
                        "est_majuscule() n'attend aucun argument",
                        node
                    )

                return target.isupper()

            if node.name == "est_alphanumerique":
                if len(arguments) != 0:
                    raise PyQRuntimeError(
                        "est_alphanumerique() n'attend aucun argument",
                        node
                    )

                return target.isalnum()

            if node.name == "est_espace":
                if len(arguments) != 0:
                    raise PyQRuntimeError(
                        "est_espace() n'attend aucun argument",
                        node
                    )

                return target.isspace()

            if node.name == "est_decimal":
                if len(arguments) != 0:
                    raise PyQRuntimeError(
                        "est_decimal() n'attend aucun argument",
                        node
                    )

                if target == "":
                    return False

                try:
                    float(target)
                    return "." in target

                except ValueError:
                    return False

            if node.name == "est_vide":
                if len(arguments) != 0:
                    raise PyQRuntimeError(
                        "est_vide() n'attend aucun argument",
                        node
                    )

                return target == ""

            if node.name == "debut":
                if len(arguments) != 1:
                    raise PyQRuntimeError(
                        "debut() attend exactement un argument",
                        node
                    )

                if not isinstance(arguments[0], int):
                    raise PyQRuntimeError(
                        "debut() attend un entier",
                        node
                    )

                return target[:arguments[0]]

            if node.name == "fin":
                if len(arguments) != 1:
                    raise PyQRuntimeError(
                        "fin() attend exactement un argument",
                        node
                    )

                if not isinstance(arguments[0], int):
                    raise PyQRuntimeError(
                        "fin() attend un entier",
                        node
                    )

                return (
                    target[-arguments[0]:]
                    if arguments[0] != 0
                    else ""
                )

            if node.name == "retirer_debut":
                if len(arguments) != 1:
                    raise PyQRuntimeError(
                        "retirer_debut() attend exactement un argument",
                        node
                    )

                if not isinstance(arguments[0], int):
                    raise PyQRuntimeError(
                        "retirer_debut() attend un entier",
                        node
                    )

                if arguments[0] < 0:
                    raise PyQRuntimeError(
                        "retirer_debut() attend un entier positif ou nul",
                        node
                    )

                return target[arguments[0]:]

        raise PyQRuntimeError(
            f"Méthode inconnue : {node.name}",
            node
        )

    def execute_ImportStatement(self, node):
        path_value = self.execute(node.path)

        if not isinstance(path_value, str):
            raise PyQRuntimeError(
                "importer() attend le chemin du module sous forme de chaîne de caractères",
                node
            )

        module_path = Path(path_value)

        if not module_path.is_absolute():
            module_path = self.base_dir / module_path

        if module_path.suffix == "":
            module_path = module_path.with_suffix(".pyq")

        module_path = module_path.resolve()

        if not module_path.exists():
            raise PyQRuntimeError(
                f"Module introuvable : {path_value}",
                node
            )

        if module_path in self.imported_files:
            return None

        try:
            source = module_path.read_text(encoding="utf-8")
        except OSError as error:
            raise PyQRuntimeError(
                f"Impossible de lire le module : {error}",
                node
            )

        self.imported_files.add(module_path)

        lexer = Lexer(source)
        tokens = lexer.tokenize()
        parser = Parser(tokens)
        program = parser.parse()

        previous_base_dir = self.base_dir
        self.base_dir = module_path.parent

        try:
            self.execute(program)
        except PyQRuntimeError:
            raise
        finally:
            self.base_dir = previous_base_dir

        return None

    def execute_FunctionCall(self, node):
        if node.name == "super":
            if node.arguments:
                raise PyQRuntimeError("super() n'attend aucun argument", node)
            if not self.method_context:
                raise PyQRuntimeError("super() doit être utilisé dans une méthode d'instance", node)
            instance, owner = self.method_context[-1]
            if owner.base is None:
                raise PyQRuntimeError("Cette classe ne possède pas de classe parente", node)
            return SuperProxy(instance, owner.base)

        positional_arguments, named_arguments = self.evaluate_call_arguments(node)

        arguments = positional_arguments

        if node.name == "iterer":
            if len(arguments) != 1 or named_arguments:
                raise PyQRuntimeError("iterer() attend exactement une collection", node)
            try:
                return PyQIterator(arguments[0])
            except TypeError as error:
                raise PyQRuntimeError("Cette valeur ne peut pas être parcourue", node) from error

        if node.name == "suivant":
            if named_arguments or len(arguments) not in (1, 2):
                raise PyQRuntimeError("suivant() attend un itérateur et éventuellement une valeur par défaut", node)
            if not isinstance(arguments[0], PyQIterator):
                raise PyQRuntimeError("suivant() attend un itérateur créé avec iterer()", node)
            try:
                return next(arguments[0])
            except StopIteration:
                if len(arguments) == 2:
                    return arguments[1]
                raise PyQRuntimeError("L'itérateur est épuisé", node)

        if node.name == "est_iterateur":
            if len(arguments) != 1 or named_arguments:
                raise PyQRuntimeError("est_iterateur() attend exactement une valeur", node)
            return isinstance(arguments[0], PyQIterator)

        if node.name == "est_parcourable":
            if len(arguments) != 1 or named_arguments:
                raise PyQRuntimeError("est_parcourable() attend exactement une valeur", node)
            try:
                iter(arguments[0])
                return True
            except TypeError:
                return False

        if node.name in ("liste", "tuple", "dictionnaire", "enumerer", "trier", "inverser"):
            if named_arguments:
                raise PyQRuntimeError(
                    f"{node.name}() n'accepte pas d'arguments nommés",
                    node
                )

            if node.name in ("liste", "tuple", "dictionnaire"):
                if len(arguments) > 1:
                    raise PyQRuntimeError(
                        f"{node.name}() attend zéro ou un argument",
                        node
                    )

                if not arguments:
                    if node.name == "liste":
                        return []
                    if node.name == "tuple":
                        return ()
                    return {}

                source = arguments[0]

                if node.name == "liste":
                    try:
                        return list(source)
                    except TypeError as error:
                        raise PyQRuntimeError(
                            "liste() attend une valeur parcourable",
                            node
                        ) from error

                if node.name == "tuple":
                    try:
                        return tuple(source)
                    except TypeError as error:
                        raise PyQRuntimeError(
                            "tuple() attend une valeur parcourable",
                            node
                        ) from error

                try:
                    return dict(source)
                except (TypeError, ValueError) as error:
                    raise PyQRuntimeError(
                        "dictionnaire() attend un dictionnaire ou une collection de paires clé-valeur",
                        node
                    ) from error

            allowed_counts = (1, 2) if node.name in ("trier", "enumerer") else (1,)
            if len(arguments) not in allowed_counts:
                expected = "un ou deux arguments" if len(allowed_counts) == 2 else "exactement un argument"
                raise PyQRuntimeError(
                    f"{node.name}() attend {expected}",
                    node
                )

            try:
                if node.name == "enumerer":
                    start = arguments[1] if len(arguments) == 2 else 0
                    if not isinstance(start, int) or isinstance(start, bool):
                        raise PyQRuntimeError("Le deuxième argument de enumerer() doit être un entier", node)
                    return list(enumerate(arguments[0], start))
                if node.name == "inverser":
                    return list(reversed(arguments[0]))
                reverse = bool(arguments[1]) if len(arguments) == 2 else False
                return sorted(arguments[0], reverse=reverse)
            except (TypeError, ValueError) as error:
                raise PyQRuntimeError(
                    f"Impossible d'utiliser {node.name}() avec cette valeur",
                    node
                ) from error

        if node.name == "ensemble":
            if len(arguments) > 1 or named_arguments:
                raise PyQRuntimeError("ensemble() attend zéro ou un argument", node)
            if not arguments:
                return set()
            try:
                return set(arguments[0])
            except TypeError as error:
                raise PyQRuntimeError("ensemble() attend une valeur parcourable contenant des éléments non modifiables", node) from error

        if node.name in ("texte", "entier", "decimal", "booleen", "type_de"):
            if len(arguments) != 1 or named_arguments:
                raise PyQRuntimeError(
                    f"{node.name}() attend exactement un argument",
                    node
                )

            value = arguments[0]

            if node.name == "texte":
                return self.format_value(value)

            if node.name == "booleen":
                return self.is_truthy(value)

            if node.name == "type_de":
                if value is None:
                    return "nul"
                if isinstance(value, bool):
                    return "booleen"
                if isinstance(value, int):
                    return "entier"
                if isinstance(value, float):
                    return "decimal"
                if isinstance(value, str):
                    return "texte"
                if isinstance(value, list):
                    return "liste"
                if isinstance(value, tuple):
                    return "tuple"
                if isinstance(value, dict):
                    return "dictionnaire"
                if isinstance(value, set):
                    return "ensemble"
                if isinstance(value, ClassValue):
                    return "classe"
                if isinstance(value, Instance):
                    return "instance"
                if isinstance(value, PyQIterator):
                    return "iterateur"
                return "objet"

            if node.name == "entier":
                if isinstance(value, bool):
                    return int(value)
                try:
                    return int(value)
                except (TypeError, ValueError, OverflowError) as error:
                    raise PyQRuntimeError(
                        "entier() ne peut pas convertir cette valeur",
                        node
                    ) from error

            if node.name == "decimal":
                if isinstance(value, bool):
                    return float(value)
                try:
                    return float(value)
                except (TypeError, ValueError, OverflowError) as error:
                    raise PyQRuntimeError(
                        "decimal() ne peut pas convertir cette valeur",
                        node
                    ) from error

        if node.name == "est_de":
            if len(arguments) != 2 or named_arguments:
                raise PyQRuntimeError("est_de() attend une instance et une classe", node)
            instance, class_value = arguments
            if not isinstance(instance, Instance) or not isinstance(class_value, ClassValue):
                return False
            current = instance.class_value
            while current is not None:
                if current is class_value:
                    return True
                current = current.base
            return False

        if node.name == "sous_classe":
            if len(arguments) != 2 or named_arguments:
                raise PyQRuntimeError("sous_classe() attend deux classes", node)
            child, parent = arguments
            if not isinstance(child, ClassValue) or not isinstance(parent, ClassValue):
                return False
            current = child.base
            while current is not None:
                if current is parent:
                    return True
                current = current.base
            return False

        if node.name in (
            "est_nombre", "est_texte", "est_liste",
            "est_tuple", "est_dictionnaire", "est_booleen",
            "est_nul", "est_ensemble", "est_fonction",
            "est_classe", "est_instance"
        ):
            if len(arguments) != 1 or named_arguments:
                raise PyQRuntimeError(
                    f"{node.name}() attend exactement un argument",
                    node
                )

            value = arguments[0]

            if node.name == "est_nombre":
                return isinstance(value, (int, float)) and not isinstance(value, bool)
            if node.name == "est_texte":
                return isinstance(value, str)
            if node.name == "est_liste":
                return isinstance(value, list)
            if node.name == "est_tuple":
                return isinstance(value, tuple)
            if node.name == "est_dictionnaire":
                return isinstance(value, dict)
            if node.name == "est_booleen":
                return isinstance(value, bool)
            if node.name == "est_nul":
                return value is None
            if node.name == "est_ensemble":
                return isinstance(value, set)
            if node.name == "est_fonction":
                return isinstance(value, Function)
            if node.name == "est_classe":
                return isinstance(value, ClassValue)
            return isinstance(value, Instance)

        if node.name == "puissance":
            if len(arguments) != 2 or named_arguments:
                raise PyQRuntimeError(
                    "puissance() attend exactement deux arguments : la base et l'exposant",
                    node
                )

            base, exponent = arguments

            if (
                not isinstance(base, (int, float))
                or isinstance(base, bool)
                or not isinstance(exponent, (int, float))
                or isinstance(exponent, bool)
            ):
                raise PyQRuntimeError(
                    "puissance() attend deux nombres",
                    node
                )

            try:
                return base ** exponent
            except (OverflowError, ZeroDivisionError, ValueError) as error:
                raise PyQRuntimeError(
                    "Impossible de calculer cette puissance",
                    node
                ) from error

        if node.name == "plafond":
            if len(arguments) != 1 or named_arguments:
                raise PyQRuntimeError(
                    "plafond() attend exactement un argument",
                    node
                )

            value = arguments[0]

            if not isinstance(value, (int, float)) or isinstance(value, bool):
                raise PyQRuntimeError(
                    "plafond() attend un nombre",
                    node
                )

            return math.ceil(value)

        if node.name == "plancher":
            if len(arguments) != 1 or named_arguments:
                raise PyQRuntimeError(
                    "plancher() attend exactement un argument",
                    node
                )

            value = arguments[0]

            if not isinstance(value, (int, float)) or isinstance(value, bool):
                raise PyQRuntimeError(
                    "plancher() attend un nombre",
                    node
                )

            return math.floor(value)

        if node.name == "diviser_entier":
            if len(arguments) != 2 or named_arguments:
                raise PyQRuntimeError(
                    "diviser_entier() attend exactement deux arguments",
                    node
                )

            dividend, divisor = arguments

            if (
                not isinstance(dividend, (int, float))
                or isinstance(dividend, bool)
                or not isinstance(divisor, (int, float))
                or isinstance(divisor, bool)
            ):
                raise PyQRuntimeError(
                    "diviser_entier() attend deux nombres",
                    node
                )

            if divisor == 0:
                raise PyQRuntimeError(
                    "Division par zéro dans diviser_entier()",
                    node
                )

            try:
                return dividend // divisor
            except (OverflowError, ValueError) as error:
                raise PyQRuntimeError(
                    "Impossible d'effectuer cette division entière",
                    node
                ) from error

        if node.name == "factorielle":
            if len(arguments) != 1 or named_arguments:
                raise PyQRuntimeError(
                    "factorielle() attend exactement un argument",
                    node
                )

            value = arguments[0]

            if not isinstance(value, int) or isinstance(value, bool):
                raise PyQRuntimeError(
                    "factorielle() attend un entier",
                    node
                )

            if value < 0:
                raise PyQRuntimeError(
                    "factorielle() attend un entier positif ou nul",
                    node
                )

            return math.factorial(value)

        if node.name == "racine_carree":
            if len(arguments) != 1 or named_arguments:
                raise PyQRuntimeError(
                    "racine_carree() attend exactement un argument",
                    node
                )

            value = arguments[0]

            if not isinstance(value, (int, float)) or isinstance(value, bool):
                raise PyQRuntimeError(
                    "racine_carree() attend un nombre",
                    node
                )

            if value < 0:
                raise PyQRuntimeError(
                    "racine_carree() ne peut pas calculer la racine d'un nombre négatif",
                    node
                )

            return math.sqrt(value)

        if node.name in ("sinus", "cosinus", "tangente", "degres", "radians", "exponentielle"):
            if len(arguments) != 1 or named_arguments:
                raise PyQRuntimeError(
                    f"{node.name}() attend exactement un nombre",
                    node
                )

            value = arguments[0]
            if not isinstance(value, (int, float)) or isinstance(value, bool):
                raise PyQRuntimeError(
                    f"{node.name}() attend un nombre",
                    node
                )

            try:
                if node.name == "sinus":
                    return math.sin(value)
                if node.name == "cosinus":
                    return math.cos(value)
                if node.name == "tangente":
                    return math.tan(value)
                if node.name == "degres":
                    return math.degrees(value)
                if node.name == "radians":
                    return math.radians(value)
                return math.exp(value)
            except (OverflowError, ValueError) as error:
                raise PyQRuntimeError(
                    f"Calcul impossible avec {node.name}()",
                    node
                ) from error

        if node.name == "logarithme":
            if named_arguments or len(arguments) not in (1, 2):
                raise PyQRuntimeError(
                    "logarithme() attend une valeur et éventuellement une base",
                    node
                )

            value = arguments[0]
            base = arguments[1] if len(arguments) == 2 else None
            if not isinstance(value, (int, float)) or isinstance(value, bool):
                raise PyQRuntimeError("logarithme() attend un nombre", node)
            if value <= 0:
                raise PyQRuntimeError("logarithme() attend une valeur strictement positive", node)
            if base is not None:
                if not isinstance(base, (int, float)) or isinstance(base, bool):
                    raise PyQRuntimeError("La base de logarithme() doit être un nombre", node)
                if base <= 0 or base == 1:
                    raise PyQRuntimeError("La base de logarithme() doit être positive et différente de 1", node)
                return math.log(value, base)
            return math.log(value)

        if node.name == "arrondir":
            if named_arguments or len(arguments) not in (1, 2):
                raise PyQRuntimeError(
                    "arrondir() attend un nombre et éventuellement le nombre de décimales",
                    node
                )

            value = arguments[0]
            digits = arguments[1] if len(arguments) == 2 else 0

            if not isinstance(value, (int, float)) or isinstance(value, bool):
                raise PyQRuntimeError(
                    "arrondir() attend un nombre à arrondir",
                    node
                )

            if not isinstance(digits, int) or isinstance(digits, bool):
                raise PyQRuntimeError(
                    "Le nombre de décimales d'arrondir() doit être un entier",
                    node
                )

            return round(value, digits)

        if node.name == "valeur_absolue":
            if len(arguments) != 1 or named_arguments:
                raise PyQRuntimeError(
                    "valeur_absolue() attend exactement un argument",
                    node
                )

            value = arguments[0]

            if not isinstance(value, (int, float)) or isinstance(value, bool):
                raise PyQRuntimeError(
                    "valeur_absolue() attend un nombre",
                    node
                )

            return abs(value)

        if node.name in ("tous", "au_moins_un"):
            if len(arguments) != 1 or named_arguments:
                raise PyQRuntimeError(
                    f"{node.name}() attend exactement une collection",
                    node
                )

            try:
                values = iter(arguments[0])
            except TypeError as error:
                raise PyQRuntimeError(
                    f"{node.name}() attend une valeur parcourable",
                    node
                ) from error

            if node.name == "tous":
                return all(self.is_truthy(value) for value in values)
            return any(self.is_truthy(value) for value in values)

        if node.name == "somme":
            if named_arguments or len(arguments) not in (1, 2):
                raise PyQRuntimeError(
                    "somme() attend un itérable et éventuellement une valeur de départ",
                    node
                )

            iterable = arguments[0]
            start = arguments[1] if len(arguments) == 2 else 0

            if not isinstance(iterable, (list, tuple, range, set)):
                raise PyQRuntimeError(
                    "somme() attend une liste, un tuple, un ensemble ou un intervalle",
                    node
                )

            if not isinstance(start, (int, float)) or isinstance(start, bool):
                raise PyQRuntimeError(
                    "La valeur de départ de somme() doit être un nombre",
                    node
                )

            total = start

            for value in iterable:
                if not isinstance(value, (int, float)) or isinstance(value, bool):
                    raise PyQRuntimeError(
                        "somme() ne peut additionner que des nombres",
                        node
                    )

                total += value

            return total

        if node.name in ("minimum", "maximum"):
            if named_arguments:
                raise PyQRuntimeError(
                    f"{node.name}() n'accepte pas d'arguments nommés",
                    node
                )

            if len(arguments) == 0:
                raise PyQRuntimeError(
                    f"{node.name}() attend au moins un argument",
                    node
                )

            if len(arguments) == 1:
                iterable = arguments[0]

                if not isinstance(iterable, (str, list, tuple, range, dict, set)):
                    raise PyQRuntimeError(
                        f"{node.name}() attend une chaîne, une liste, un tuple, un dictionnaire, un ensemble ou un intervalle",
                        node
                    )

                values = list(iterable)

                if not values:
                    raise PyQRuntimeError(
                        f"{node.name}() ne peut pas être utilisé avec une collection vide",
                        node
                    )
            else:
                values = arguments

            try:
                result = values[0]

                for value in values[1:]:
                    if (
                        (node.name == "minimum" and value < result)
                        or (node.name == "maximum" and value > result)
                    ):
                        result = value

                return result
            except TypeError:
                raise PyQRuntimeError(
                    f"{node.name}() ne peut pas comparer ces valeurs entre elles",
                    node
                )

        if node.name == "taille":
            if len(arguments) != 1 or named_arguments:
                raise PyQRuntimeError(
                    "taille() attend exactement un argument",
                    node
                )

            value = arguments[0]

            if isinstance(value, (str, list, tuple, dict, range, set)):
                return len(value)

            raise PyQRuntimeError(
                "taille() attend une chaîne, une liste, un tuple, un dictionnaire, un ensemble ou un intervalle",
                node
            )

        if node.name == "intervalle":
            if named_arguments:
                raise PyQRuntimeError(
                    "intervalle() n'accepte pas d'arguments nommés",
                    node
                )

            if len(arguments) not in (1, 2, 3):
                raise PyQRuntimeError(
                    "intervalle() attend un, deux ou trois arguments",
                    node
                )

            if not all(
                isinstance(value, int) and not isinstance(value, bool)
                for value in arguments
            ):
                raise PyQRuntimeError(
                    "Les arguments d'intervalle() doivent être des entiers",
                    node
                )

            if len(arguments) == 1:
                return range(arguments[0])

            if len(arguments) == 2:
                return range(arguments[0], arguments[1])

            if arguments[2] == 0:
                raise PyQRuntimeError(
                    "Le pas d'intervalle() ne peut pas être zéro",
                    node
                )

            return range(
                arguments[0],
                arguments[1],
                arguments[2]
            )

        if node.name == "zipper":
            if len(arguments) < 2 or named_arguments:
                raise PyQRuntimeError("zipper() attend au moins deux collections", node)
            try:
                return [tuple(items) for items in zip(*arguments)]
            except TypeError as error:
                raise PyQRuntimeError("Chaque argument de zipper() doit être parcourable", node) from error

        if node.name == "aplatir":
            if len(arguments) != 1 or named_arguments:
                raise PyQRuntimeError("aplatir() attend une collection", node)
            try:
                values = list(arguments[0])
            except TypeError as error:
                raise PyQRuntimeError("aplatir() attend une collection parcourable", node) from error
            result = []
            for value in values:
                if isinstance(value, (list, tuple)):
                    result.extend(value)
                else:
                    result.append(value)
            return result

        if node.name == "regrouper":
            if len(arguments) != 2 or named_arguments:
                raise PyQRuntimeError("regrouper() attend une collection et une taille", node)
            try:
                values = list(arguments[0])
            except TypeError as error:
                raise PyQRuntimeError("Le premier argument de regrouper() doit être parcourable", node) from error
            size = arguments[1]
            if not isinstance(size, int) or isinstance(size, bool) or size <= 0:
                raise PyQRuntimeError("La taille de regrouper() doit être un entier strictement positif", node)
            return [values[index:index + size] for index in range(0, len(values), size)]

        if node.name == "premier":
            if len(arguments) != 1 or named_arguments:
                raise PyQRuntimeError("premier() attend une collection", node)
            try:
                return next(iter(arguments[0]))
            except (TypeError, StopIteration) as error:
                raise PyQRuntimeError("premier() attend une collection non vide", node) from error

        if node.name == "dernier":
            if len(arguments) != 1 or named_arguments:
                raise PyQRuntimeError("dernier() attend une collection", node)
            try:
                values = list(arguments[0])
            except TypeError as error:
                raise PyQRuntimeError("dernier() attend une collection parcourable", node) from error
            if not values:
                raise PyQRuntimeError("dernier() attend une collection non vide", node)
            return values[-1]

        if node.name == "aleatoire":
            if arguments or named_arguments:
                raise PyQRuntimeError("aleatoire() n'attend aucun argument", node)
            return random.random()

        if node.name == "aleatoire_entier":
            if len(arguments) != 2 or named_arguments:
                raise PyQRuntimeError("aleatoire_entier() attend deux entiers", node)
            minimum, maximum = arguments
            if any(not isinstance(value, int) or isinstance(value, bool) for value in arguments):
                raise PyQRuntimeError("aleatoire_entier() attend deux entiers", node)
            if minimum > maximum:
                raise PyQRuntimeError("La borne minimale ne peut pas dépasser la borne maximale", node)
            return random.randint(minimum, maximum)

        if node.name == "choisir":
            if len(arguments) != 1 or named_arguments:
                raise PyQRuntimeError("choisir() attend une collection", node)
            try:
                values = list(arguments[0])
            except TypeError as error:
                raise PyQRuntimeError("choisir() attend une valeur parcourable", node) from error
            if not values:
                raise PyQRuntimeError("choisir() ne peut pas choisir dans une collection vide", node)
            return random.choice(values)

        if node.name == "melanger":
            if len(arguments) != 1 or named_arguments:
                raise PyQRuntimeError("melanger() attend une collection", node)
            try:
                values = list(arguments[0])
            except TypeError as error:
                raise PyQRuntimeError("melanger() attend une valeur parcourable", node) from error
            random.shuffle(values)
            return values

        if node.name in ("pgcd", "ppcm"):
            if len(arguments) != 2 or named_arguments:
                raise PyQRuntimeError(f"{node.name}() attend exactement deux entiers", node)
            left, right = arguments
            if any(not isinstance(value, int) or isinstance(value, bool) for value in arguments):
                raise PyQRuntimeError(f"{node.name}() attend deux entiers", node)
            divisor = math.gcd(left, right)
            if node.name == "pgcd":
                return divisor
            if divisor == 0:
                return 0
            return abs(left // divisor * right)

        if node.name == "puissance_modulaire":
            if len(arguments) != 3 or named_arguments:
                raise PyQRuntimeError("puissance_modulaire() attend trois entiers", node)
            base, exponent, modulus = arguments
            if any(not isinstance(value, int) or isinstance(value, bool) for value in arguments):
                raise PyQRuntimeError("puissance_modulaire() attend trois entiers", node)
            if exponent < 0:
                raise PyQRuntimeError("L'exposant de puissance_modulaire() doit être positif ou nul", node)
            if modulus == 0:
                raise PyQRuntimeError("Le modulo de puissance_modulaire() ne peut pas être zéro", node)
            return pow(base, exponent, modulus)

        if node.name in ("est_premier", "diviseurs", "nombres_premiers"):
            if len(arguments) != 1 or named_arguments:
                raise PyQRuntimeError(f"{node.name}() attend exactement un entier", node)
            value = arguments[0]
            if not isinstance(value, int) or isinstance(value, bool):
                raise PyQRuntimeError(f"{node.name}() attend un entier", node)
            if node.name == "est_premier":
                if value < 2:
                    return False
                if value % 2 == 0:
                    return value == 2
                divisor = 3
                while divisor * divisor <= value:
                    if value % divisor == 0:
                        return False
                    divisor += 2
                return True
            if value < 0 or (node.name == "diviseurs" and value == 0):
                raise PyQRuntimeError(f"{node.name}() attend un entier positif ou nul", node)
            if node.name == "nombres_premiers":
                sieve = [True] * (value + 1)
                if value >= 0:
                    sieve[0] = False
                if value >= 1:
                    sieve[1] = False
                candidate = 2
                while candidate * candidate <= value:
                    if sieve[candidate]:
                        for multiple in range(candidate * candidate, value + 1, candidate):
                            sieve[multiple] = False
                    candidate += 1
                return [number for number, prime in enumerate(sieve) if prime]
            result = set()
            divisor = 1
            while divisor * divisor <= value:
                if value % divisor == 0:
                    result.add(divisor)
                    result.add(value // divisor)
                divisor += 1
            return sorted(result)

        if node.name == "affirmer":
            if named_arguments or len(arguments) not in (1, 2):
                raise PyQRuntimeError("affirmer() attend une condition et éventuellement un message", node)
            if not self.is_truthy(arguments[0]):
                message = arguments[1] if len(arguments) == 2 else "Condition non vérifiée"
                raise PyQRuntimeError(self.format_value(message), node)
            return None

        if node.name in ("est_pair", "est_impair"):
            if len(arguments) != 1 or named_arguments:
                raise PyQRuntimeError(f"{node.name}() attend exactement un entier", node)
            value = arguments[0]
            if not isinstance(value, int) or isinstance(value, bool):
                raise PyQRuntimeError(f"{node.name}() attend un entier", node)
            return value % 2 == (0 if node.name == "est_pair" else 1)

        if node.name == "quotient_reste":
            if len(arguments) != 2 or named_arguments:
                raise PyQRuntimeError("quotient_reste() attend exactement deux entiers", node)
            dividend, divisor = arguments
            if any(not isinstance(value, int) or isinstance(value, bool) for value in arguments):
                raise PyQRuntimeError("quotient_reste() attend deux entiers", node)
            if divisor == 0:
                raise PyQRuntimeError("Division par zéro dans quotient_reste()", node)
            return divmod(dividend, divisor)

        if node.name in ("moyenne", "mediane", "etendue"):
            if len(arguments) != 1 or named_arguments:
                raise PyQRuntimeError(f"{node.name}() attend une collection de nombres", node)
            try:
                values = list(arguments[0])
            except TypeError as error:
                raise PyQRuntimeError(f"{node.name}() attend une collection parcourable", node) from error
            if not values:
                raise PyQRuntimeError(f"{node.name}() ne peut pas traiter une collection vide", node)
            if any(not isinstance(value, (int, float)) or isinstance(value, bool) for value in values):
                raise PyQRuntimeError(f"{node.name}() ne peut traiter que des nombres", node)
            if node.name == "moyenne":
                return sum(values) / len(values)
            if node.name == "etendue":
                return max(values) - min(values)
            ordered = sorted(values)
            middle = len(ordered) // 2
            if len(ordered) % 2:
                return ordered[middle]
            return (ordered[middle - 1] + ordered[middle]) / 2

        if node.name == "afficher":
            if len(arguments) != 1 or named_arguments:
                raise PyQRuntimeError(
                    "afficher() attend exactement un argument",
                    node
                )

            self.print_value(arguments[0])
            return None

        if node.name == "demander":
            if len(arguments) != 1 or named_arguments:
                raise PyQRuntimeError(
                    "demander() attend exactement un argument",
                    node
                )

            if not isinstance(arguments[0], str):
                raise PyQRuntimeError(
                    "demander() attend une chaîne de caractères",
                    node
                )

            try:
                return input(arguments[0])
            except EOFError:
                return ""

        if node.name == "json_texte":
            if named_arguments or len(arguments) not in (1, 2):
                raise PyQRuntimeError("json_texte() attend une valeur et éventuellement une indentation", node)
            indent = arguments[1] if len(arguments) == 2 else None
            if indent is not None and (not isinstance(indent, int) or isinstance(indent, bool) or indent < 0):
                raise PyQRuntimeError("L'indentation de json_texte() doit être un entier positif ou nul", node)
            try:
                return json.dumps(arguments[0], ensure_ascii=False, indent=indent)
            except (TypeError, ValueError) as error:
                raise PyQRuntimeError("Cette valeur ne peut pas être convertie en JSON", node) from error

        if node.name == "lire_json_texte":
            if len(arguments) != 1 or named_arguments or not isinstance(arguments[0], str):
                raise PyQRuntimeError("lire_json_texte() attend une chaîne JSON", node)
            try:
                return json.loads(arguments[0])
            except (json.JSONDecodeError, TypeError) as error:
                raise PyQRuntimeError("Le texte fourni ne contient pas un JSON valide", node) from error

        if node.name == "lire_json":
            if len(arguments) != 1 or named_arguments or not isinstance(arguments[0], str):
                raise PyQRuntimeError("lire_json() attend un chemin sous forme de chaîne", node)
            path = self.base_dir / arguments[0]
            try:
                return json.loads(path.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError) as error:
                raise PyQRuntimeError(f"Impossible de lire un fichier JSON valide : {arguments[0]}", node) from error

        if node.name == "écrire_json":
            if named_arguments or len(arguments) not in (2, 3):
                raise PyQRuntimeError("écrire_json() attend un chemin, une valeur et éventuellement une indentation", node)
            if not isinstance(arguments[0], str):
                raise PyQRuntimeError("écrire_json() attend un chemin sous forme de chaîne", node)
            indent = arguments[2] if len(arguments) == 3 else 4
            if not isinstance(indent, int) or isinstance(indent, bool) or indent < 0:
                raise PyQRuntimeError("L'indentation de écrire_json() doit être un entier positif ou nul", node)
            try:
                serialized = json.dumps(arguments[1], ensure_ascii=False, indent=indent)
                path = self.base_dir / arguments[0]
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(serialized, encoding="utf-8")
            except (OSError, TypeError, ValueError) as error:
                raise PyQRuntimeError(f"Impossible d'écrire le fichier JSON : {arguments[0]}", node) from error
            return None

        if node.name in ("date_actuelle", "heure_actuelle", "date_heure_actuelle"):
            if arguments or named_arguments:
                raise PyQRuntimeError(f"{node.name}() n'attend aucun argument", node)
            current = datetime.now()
            if node.name == "date_actuelle":
                return current.date().isoformat()
            if node.name == "heure_actuelle":
                return current.time().isoformat(timespec="seconds")
            return current.isoformat(timespec="seconds")

        if node.name == "formater_date":
            if len(arguments) != 2 or named_arguments or not all(isinstance(value, str) for value in arguments):
                raise PyQRuntimeError("formater_date() attend une date ISO et un format", node)
            try:
                value = datetime.fromisoformat(arguments[0])
                return value.strftime(arguments[1])
            except ValueError as error:
                raise PyQRuntimeError("Date ou format invalide dans formater_date()", node) from error

        if node.name == "date_depuis_texte":
            if len(arguments) != 2 or named_arguments or not all(isinstance(value, str) for value in arguments):
                raise PyQRuntimeError("date_depuis_texte() attend un texte et son format", node)
            try:
                return datetime.strptime(arguments[0], arguments[1]).isoformat()
            except ValueError as error:
                raise PyQRuntimeError("Le texte ne correspond pas au format de date indiqué", node) from error

        if node.name in ("ajouter_jours", "difference_jours"):
            expected = 2
            if len(arguments) != expected or named_arguments:
                raise PyQRuntimeError(f"{node.name}() attend deux arguments", node)
            if not isinstance(arguments[0], str):
                raise PyQRuntimeError(f"Le premier argument de {node.name}() doit être une date ISO", node)
            try:
                first_date = date.fromisoformat(arguments[0])
                if node.name == "ajouter_jours":
                    days = arguments[1]
                    if not isinstance(days, int) or isinstance(days, bool):
                        raise PyQRuntimeError("Le nombre de jours doit être un entier", node)
                    return (first_date + timedelta(days=days)).isoformat()
                if not isinstance(arguments[1], str):
                    raise PyQRuntimeError("Le deuxième argument de difference_jours() doit être une date ISO", node)
                second_date = date.fromisoformat(arguments[1])
                return (second_date - first_date).days
            except ValueError as error:
                raise PyQRuntimeError("Date invalide : utilisez le format AAAA-MM-JJ", node) from error

        if node.name == "chemin_existe":
            if len(arguments) != 1 or named_arguments or not isinstance(arguments[0], str):
                raise PyQRuntimeError("chemin_existe() attend un chemin sous forme de chaîne", node)
            return (self.base_dir / arguments[0]).exists()

        if node.name == "est_fichier":
            if len(arguments) != 1 or named_arguments or not isinstance(arguments[0], str):
                raise PyQRuntimeError("est_fichier() attend un chemin sous forme de chaîne", node)
            return (self.base_dir / arguments[0]).is_file()

        if node.name == "est_dossier":
            if len(arguments) != 1 or named_arguments or not isinstance(arguments[0], str):
                raise PyQRuntimeError("est_dossier() attend un chemin sous forme de chaîne", node)
            return (self.base_dir / arguments[0]).is_dir()

        if node.name == "creer_dossier":
            if len(arguments) not in (1, 2) or named_arguments or not isinstance(arguments[0], str):
                raise PyQRuntimeError("creer_dossier() attend un chemin et éventuellement un booléen", node)
            parents = arguments[1] if len(arguments) == 2 else True
            if not isinstance(parents, bool):
                raise PyQRuntimeError("Le deuxième argument de creer_dossier() doit être un booléen", node)
            try:
                (self.base_dir / arguments[0]).mkdir(parents=parents, exist_ok=True)
            except OSError as error:
                raise PyQRuntimeError(f"Impossible de créer le dossier : {arguments[0]}", node) from error
            return None

        if node.name == "lister_fichiers":
            if len(arguments) not in (0, 1) or named_arguments:
                raise PyQRuntimeError("lister_fichiers() attend éventuellement un chemin", node)
            directory = arguments[0] if arguments else "."
            if not isinstance(directory, str):
                raise PyQRuntimeError("Le chemin de lister_fichiers() doit être une chaîne", node)
            try:
                return sorted(item.name for item in (self.base_dir / directory).iterdir())
            except OSError as error:
                raise PyQRuntimeError(f"Impossible de lister le dossier : {directory}", node) from error

        if node.name == "supprimer_fichier":
            if len(arguments) != 1 or named_arguments or not isinstance(arguments[0], str):
                raise PyQRuntimeError("supprimer_fichier() attend un chemin sous forme de chaîne", node)
            path = self.base_dir / arguments[0]
            try:
                if not path.is_file():
                    raise PyQRuntimeError(f"Fichier introuvable : {arguments[0]}", node)
                path.unlink()
            except OSError as error:
                raise PyQRuntimeError(f"Impossible de supprimer le fichier : {arguments[0]}", node) from error
            return None

        if node.name in ("nom_fichier", "extension_fichier", "chemin_parent"):
            if len(arguments) != 1 or named_arguments or not isinstance(arguments[0], str):
                raise PyQRuntimeError(f"{node.name}() attend un chemin sous forme de chaîne", node)
            path = Path(arguments[0])
            if node.name == "nom_fichier":
                return path.name
            if node.name == "extension_fichier":
                return path.suffix
            return str(path.parent)

        if node.name == "lire_fichier":
            if len(arguments) != 1 or named_arguments:
                raise PyQRuntimeError(
                    "lire_fichier() attend exactement un argument",
                    node
                )

            if not isinstance(arguments[0], str):
                raise PyQRuntimeError(
                    "lire_fichier() attend un chemin sous forme de chaîne de caractères",
                    node
                )

            path = self.base_dir / arguments[0]

            try:
                return path.read_text(encoding="utf-8")
            except OSError as error:
                raise PyQRuntimeError(
                    f"Impossible de lire le fichier : {arguments[0]}",
                    node
                ) from error

        if node.name == "écrire_fichier":
            if len(arguments) != 2 or named_arguments:
                raise PyQRuntimeError(
                    "écrire_fichier() attend exactement deux arguments",
                    node
                )

            if not isinstance(arguments[0], str):
                raise PyQRuntimeError(
                    "écrire_fichier() attend un chemin sous forme de chaîne de caractères",
                    node
                )

            if not isinstance(arguments[1], str):
                raise PyQRuntimeError(
                    "écrire_fichier() attend un contenu sous forme de chaîne de caractères",
                    node
                )

            path = self.base_dir / arguments[0]

            try:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(arguments[1], encoding="utf-8")
            except OSError as error:
                raise PyQRuntimeError(
                    f"Impossible d'écrire le fichier : {arguments[0]}",
                    node
                ) from error

            return None

        if node.name in ("transformer", "filtrer", "appliquer", "reduire"):
            if named_arguments:
                raise PyQRuntimeError(
                    f"{node.name}() n'accepte pas d'arguments nommés",
                    node
                )

            expected = 2
            if len(arguments) != expected:
                raise PyQRuntimeError(
                    f"{node.name}() attend {expected} arguments",
                    node
                )

            function = arguments[0] if node.name != "reduire" else arguments[0]
            if not isinstance(function, Function):
                raise PyQRuntimeError(
                    f"Le premier argument de {node.name}() doit être une fonction PyQ",
                    node
                )

            if node.name == "appliquer":
                return self.invoke_function(function, arguments[1:], node)

            if node.name == "reduire":
                iterable = arguments[1]
                try:
                    iterator = iter(iterable)
                    result = next(iterator)
                except (TypeError, StopIteration) as error:
                    raise PyQRuntimeError(
                        "reduire() attend une collection non vide",
                        node
                    ) from error

                for item in iterator:
                    result = self.invoke_function(function, [result, item], node)
                return result

            try:
                iterable = iter(arguments[1])
            except TypeError as error:
                raise PyQRuntimeError(
                    f"{node.name}() attend une collection parcourable",
                    node
                ) from error

            result = []
            for item in iterable:
                value = self.invoke_function(function, [item], node)
                if node.name == "transformer":
                    result.append(value)
                elif self.is_truthy(value):
                    result.append(item)
            return result

        try:
            function = self.environment.get(node.name)

        except KeyError:
            raise PyQRuntimeError(
                f"Fonction inconnue : {node.name}",
                node
            )

        if isinstance(function, ClassValue):
            instance = Instance(function)
            initializer = function.find_method("initialiser") or function.find_method("__init__")
            if initializer is not None:
                _, owner = function.find_method_owner("initialiser")
                if owner is None:
                    _, owner = function.find_method_owner("__init__")
                self.invoke_function(initializer, [instance] + positional_arguments, node, named_arguments, owner, instance)
            elif positional_arguments or named_arguments:
                raise PyQRuntimeError(f"Le constructeur de {function.name} n'accepte aucun argument", node)
            return instance

        if not isinstance(function, Function):
            raise PyQRuntimeError(
                f"{node.name} n'est pas une fonction",
                node
            )

        return self.invoke_function(function, positional_arguments, node, named_arguments)

    def invoke_function(self, function, arguments, node=None, named_arguments=None, method_owner=None, method_instance=None):
        named_arguments = named_arguments or {}
        signature = function.signature
        positional_only = signature["positional_only"]
        positional_or_keyword = signature["positional_or_keyword"]
        keyword_only = signature["keyword_only"]
        positional_names = positional_only + positional_or_keyword
        parameter_values = {}
        for index, value in enumerate(arguments[:len(positional_names)]):
            parameter_values[positional_names[index]] = value
        if len(arguments) > len(positional_names) and signature["vararg"] is None:
            raise PyQRuntimeError(f"La fonction {function.name} reçoit trop d'arguments positionnels", node)
        extra_positional = tuple(arguments[len(positional_names):])
        extra_named = {}
        for name, value in named_arguments.items():
            if name in positional_only:
                if signature["kwarg"] is None:
                    raise PyQRuntimeError(f"{name} est un paramètre positionnel uniquement", node)
                extra_named[name] = value
            elif name not in positional_or_keyword and name not in keyword_only:
                if signature["kwarg"] is None:
                    raise PyQRuntimeError(f"La fonction {function.name} n'a pas de paramètre nommé : {name}", node)
                extra_named[name] = value
            elif name in parameter_values:
                raise PyQRuntimeError(f"L'argument {name} a été fourni plusieurs fois", node)
            else:
                parameter_values[name] = value

        defaults_by_name = function.defaults
        if isinstance(defaults_by_name, list):
            defaults_by_name = {}
            defaults_start = len(positional_names) - len(function.defaults)
            for index, value in enumerate(function.defaults):
                defaults_by_name[positional_names[defaults_start + index]] = value
        missing = [name for name in positional_names + keyword_only
                   if name not in parameter_values and name not in defaults_by_name]
        if missing:
            raise PyQRuntimeError(
                f"La fonction {function.name} a des paramètres obligatoires manquants : {', '.join(missing)}", node
            )
        function_environment = Environment(function.closure)
        for parameter in positional_names + keyword_only:
            function_environment.define(parameter, parameter_values.get(parameter, defaults_by_name.get(parameter)))
        if signature["vararg"]:
            function_environment.define(signature["vararg"], extra_positional)
        if signature["kwarg"]:
            function_environment.define(signature["kwarg"], extra_named)
        previous_environment = self.environment
        self.environment = function_environment
        if method_owner is not None and method_instance is not None:
            self.method_context.append((method_instance, method_owner))
        try:
            for statement in function.body:
                self.execute(statement)
        except ReturnSignal as signal:
            return signal.value
        finally:
            if method_owner is not None and method_instance is not None:
                self.method_context.pop()
            self.environment = previous_environment
        return None

    def execute_VariableAssignment(self, node):
        value = self.execute(node.value)

        self.environment.set(
            node.name,
            value
        )

        return value

    def execute_ChainedAssignment(self, node):
        value = self.execute(node.value)
        for name in node.names:
            self.environment.set(name, value)
        return value

    def execute_UnpackAssignment(self, node):
        value = self.execute(node.value)
        self.assign_unpack_targets(node.targets, value, node)
        return value

    def assign_unpack_targets(self, targets, value, node):
        try:
            values = list(value)
        except TypeError as error:
            raise PyQRuntimeError(
                "La valeur affectée n'est pas parcourable",
                node
            ) from error

        starred = [
            index for index, target in enumerate(targets)
            if isinstance(target, StarredTarget)
        ]
        if len(starred) > 1:
            raise PyQRuntimeError(
                "Une affectation ne peut contenir qu'une cible étoilée par niveau",
                node
            )

        if not starred:
            if len(values) != len(targets):
                raise PyQRuntimeError(
                    f"Déballage impossible : {len(targets)} cible(s) pour {len(values)} valeur(s)",
                    node
                )
            assigned = values
        else:
            star = starred[0]
            required = len(targets) - 1
            if len(values) < required:
                raise PyQRuntimeError(
                    f"Déballage impossible : au moins {required} valeur(s) attendue(s)",
                    node
                )
            tail_count = len(targets) - star - 1
            assigned = (
                values[:star]
                + [values[star:len(values) - tail_count if tail_count else None]]
                + (values[-tail_count:] if tail_count else [])
            )

        for target, assigned_value in zip(targets, assigned):
            if isinstance(target, StarredTarget):
                target = target.target
            if isinstance(target, list):
                self.assign_unpack_targets(target, assigned_value, node)
            elif isinstance(target, str):
                self.environment.set(target, assigned_value)
            else:
                raise PyQRuntimeError("Cible de déballage invalide", node)

    def execute_CompoundAssignment(self, node):
        current = self.environment.get(node.name)
        value = self.execute(node.value)
        result = self.apply_augmented_operator(current, value, node.operator, node)
        self.environment.set(node.name, result)
        return result

    def apply_augmented_operator(self, current, value, operator, node):
        in_place_operators = {
            "+": py_operator.iadd,
            "-": py_operator.isub,
            "*": py_operator.imul,
            "/": py_operator.itruediv,
            "//": py_operator.ifloordiv,
            "%": py_operator.imod,
            "**": py_operator.ipow,
            "&": py_operator.iand,
            "|": py_operator.ior,
            "^": py_operator.ixor,
            "<<": py_operator.ilshift,
            ">>": py_operator.irshift,
            "@": py_operator.imatmul,
        }
        operation = in_place_operators.get(operator)
        if operation is None:
            raise PyQRuntimeError(f"Opérateur d'affectation inconnu : {operator}", node)
        try:
            result = operation(current, value)
        except ZeroDivisionError as error:
            raise PyQRuntimeError("Division par zéro", node) from error
        except (TypeError, ValueError, OverflowError) as error:
            raise PyQRuntimeError("Opération impossible entre ces valeurs", node) from error
        return result

    def execute_IndexCompoundAssignment(self, node):
        target = self.execute(node.target)
        index = self.execute(node.index)
        try:
            current = target[index]
        except (IndexError, KeyError, TypeError) as error:
            raise PyQRuntimeError(f"Index ou clé invalide : {index}", node) from error
        value = self.execute(node.value)
        result = self.apply_augmented_operator(current, value, node.operator, node)
        try:
            target[index] = result
        except (IndexError, KeyError, TypeError) as error:
            raise PyQRuntimeError(f"Impossible de modifier l'index ou la clé : {index}", node) from error
        return result

    def execute_IndexAssignment(self, node):
        target = self.execute(node.target)
        index = self.execute(node.index)
        value = self.execute(node.value)

        try:
            target[index] = value

        except (IndexError, KeyError, TypeError):
            if isinstance(target, list):
                raise PyQRuntimeError(
                    f"Index de liste invalide : {index}",
                    node
                )

            if isinstance(target, dict):
                raise PyQRuntimeError(
                    f"Impossible de modifier la clé : {index}",
                    node
                )

            raise PyQRuntimeError(
                "Modification par index impossible",
                node
            )

        return value

    def execute_FunctionDefinition(self, node):
        parameters = []
        defaults = {}

        for parameter, default_node in node.parameters:
            parameters.append(parameter)

            if default_node is not None:
                defaults[parameter] = self.execute(default_node)

        function = Function(
            node.name,
            parameters,
            node.body,
            self.environment,
            defaults,
            node.signature
        )
        function.is_static = node.is_static
        function.is_property = node.is_property
        function.is_classmethod = node.is_classmethod
        function.property_name = node.property_name

        self.environment.define(
            node.name,
            function
        )

        return None

    def execute_ReturnStatement(self, node):
        value = None

        if node.value is not None:
            value = self.execute(node.value)

        raise ReturnSignal(value)

    def execute_RaiseStatement(self, node):
        value = self.execute(node.value)

        if not isinstance(value, str):
            value = self.format_value(value)

        raise PyQRuntimeError(
            value,
            node
        )

    def execute_BinaryOperation(self, node):
        left = self.execute(node.left)
        right = self.execute(node.right)

        try:
            if node.operator == "+":
                return left + right

            if node.operator == "-":
                return left - right

            if node.operator == "*":
                return left * right

            if node.operator == "/":
                return left / right

            if node.operator == "//":
                return left // right

            if node.operator == "%":
                return left % right

            if node.operator == "**":
                return left ** right

            if node.operator == "@":
                return left @ right

            if node.operator == "&":
                return left & right

            if node.operator == "|":
                return left | right

            if node.operator == "^":
                return left ^ right

            if node.operator == "<<":
                return left << right

            if node.operator == ">>":
                return left >> right

        except (TypeError, ValueError, ZeroDivisionError, OverflowError) as error:
            if isinstance(error, ZeroDivisionError):
                raise PyQRuntimeError(
                    "Division par zéro",
                    node
                )

            raise PyQRuntimeError(
                "Opération impossible entre ces valeurs",
                node
            )

        raise PyQRuntimeError(
            f"Opérateur inconnu : {node.operator}",
            node
        )

    def execute_Comparison(self, node):
        left = self.execute(node.left)
        right = self.execute(node.right)
        return self.compare_values(left, node.operator, right, node)

    def compare_values(self, left, operator, right, node):
        try:
            if operator == "==":
                return left == right

            if operator == "!=":
                return left != right

            if operator == ">":
                return left > right

            if operator == "<":
                return left < right

            if operator == ">=":
                return left >= right

            if operator == "<=":
                return left <= right

            if operator == "est":
                return left is right

            if operator == "n'est pas":
                return left is not right

            if operator == "dans":
                return left in right

            if operator == "pas dans":
                return left not in right

        except TypeError:
            raise PyQRuntimeError(
                "Comparaison impossible entre ces valeurs",
                node
            )

        raise PyQRuntimeError(
            f"Opérateur de comparaison inconnu : "
            f"{operator}",
            node
        )

    def execute_ComparisonChain(self, node):
        left = self.execute(node.operands[0])

        for operator, right_node in zip(node.operators, node.operands[1:]):
            right = self.execute(right_node)
            if not self.compare_values(left, operator, right, node):
                return False
            left = right

        return True

    def execute_LogicalOperation(self, node):
        left = self.execute(node.left)

        if node.operator == "et":
            if not self.is_truthy(left):
                return left

            return self.execute(node.right)

        if node.operator == "ou":
            if self.is_truthy(left):
                return left

            return self.execute(node.right)

        raise PyQRuntimeError(
            f"Opérateur logique inconnu : {node.operator}",
            node
        )

    def execute_ConditionalExpression(self, node):
        if self.is_truthy(self.execute(node.condition)):
            return self.execute(node.value_if_true)
        return self.execute(node.value_if_false)

    def execute_UnaryOperation(self, node):
        operand = self.execute(node.operand)

        if node.operator == "non":
            return not self.is_truthy(operand)

        if node.operator in ("-", "+"):
            try:
                return (
                    -operand
                    if node.operator == "-"
                    else +operand
                )
            except TypeError:
                raise PyQRuntimeError(
                    "Impossible de changer le signe de cette valeur",
                    node
                )

        if node.operator == "~":
            try:
                return ~operand
            except TypeError as error:
                raise PyQRuntimeError("L'opérateur '~' attend un entier", node) from error

        raise PyQRuntimeError(
            f"Opérateur unaire inconnu : {node.operator}",
            node
        )

    def execute_IfStatement(self, node):
        if self.is_truthy(
            self.execute(node.condition)
        ):
            for statement in node.body:
                self.execute(statement)

            return None

        if node.else_body is not None:
            for statement in node.else_body:
                self.execute(statement)

        return None

    def execute_WhileStatement(self, node):
        broke = False
        while self.is_truthy(
            self.execute(node.condition)
        ):
            try:
                for statement in node.body:
                    self.execute(statement)

            except BreakSignal:
                broke = True
                break

            except ContinueSignal:
                continue

        if not broke and node.else_body is not None:
            for statement in node.else_body:
                self.execute(statement)

        return None

    def execute_ForStatement(self, node):
        iterable = self.execute(node.iterable)

        try:
            values = iter(iterable)

        except TypeError:
            raise PyQRuntimeError(
                "La valeur utilisée avec 'dans' n'est pas parcourable",
                node
            )

        broke = False
        for value in values:
            if isinstance(node.variable, str):
                self.environment.set(node.variable, value)
            elif isinstance(node.variable, list):
                self.assign_unpack_targets(node.variable, value, node)
            else:
                raise PyQRuntimeError("Cible de boucle invalide", node)

            try:
                for statement in node.body:
                    self.execute(statement)

            except BreakSignal:
                broke = True
                break

            except ContinueSignal:
                continue

        if not broke and node.else_body is not None:
            for statement in node.else_body:
                self.execute(statement)

        return None

    def execute_TryStatement(self, node):
        try:
            for statement in node.body:
                self.execute(statement)

        except PyQRuntimeError as error:
            if node.except_body is None:
                raise

            if node.except_name is not None:
                self.environment.set(
                    node.except_name,
                    error.message
                )

            for statement in node.except_body:
                self.execute(statement)

        finally:
            if node.finally_body is not None:
                for statement in node.finally_body:
                    self.execute(statement)

        return None

    def execute_BreakStatement(self, node):
        raise BreakSignal()

    def execute_ContinueStatement(self, node):
        raise ContinueSignal()

    def is_truthy(self, value):
        return bool(value)

    def print_value(self, value):
        if value is None:
            print("nul")
            return

        if value is True:
            print("vrai")
            return

        if value is False:
            print("faux")
            return

        if isinstance(value, list):
            print(
                "["
                + ", ".join(
                    self.format_value(item)
                    for item in value
                )
                + "]"
            )
            return

        if isinstance(value, tuple):
            contents = ", ".join(
                self.format_value(item)
                for item in value
            )
            if len(value) == 1:
                contents += ","
            print("(" + contents + ")")
            return

        if isinstance(value, set):
            print(self.format_value(value))
            return

        if isinstance(value, dict):
            entries = []

            for key, item in value.items():
                entries.append(
                    f"{self.format_value(key)}: "
                    f"{self.format_value(item)}"
                )

            print(
                "{"
                + ", ".join(entries)
                + "}"
            )
            return

        print(self.format_value(value))

    def format_value(self, value):
        if value is None:
            return "nul"

        if value is True:
            return "vrai"

        if value is False:
            return "faux"

        if isinstance(value, str):
            return value

        if isinstance(value, bytes):
            return repr(value)

        if isinstance(value, list):
            return (
                "["
                + ", ".join(
                    self.format_value(item)
                    for item in value
                )
                + "]"
            )

        if isinstance(value, tuple):
            contents = ", ".join(
                self.format_value(item)
                for item in value
            )
            if len(value) == 1:
                contents += ","
            return "(" + contents + ")"

        if isinstance(value, set):
            return "{" + ", ".join(
                self.format_value(item)
                for item in sorted(value, key=lambda item: repr(item))
            ) + "}"

        if isinstance(value, dict):
            entries = []

            for key, item in value.items():
                entries.append(
                    f"{self.format_value(key)}: "
                    f"{self.format_value(item)}"
                )

            return (
                "{"
                + ", ".join(entries)
                + "}"
            )

        return str(value)
