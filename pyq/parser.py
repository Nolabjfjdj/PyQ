from .ast import (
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
from .lexer import Lexer


class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.position = 0

    def current(self):
        return self.tokens[self.position]

    def advance(self):
        token = self.current()
        self.position += 1
        return token

    def mark_line(self, node, line):
        node.line = line
        return node

    def error(self, message, token=None):
        if token is None:
            token = self.current()

        raise SyntaxError(
            f"Erreur de syntaxe à la ligne {token.position} : {message}"
        )

    def expect(self, token_type):
        token = self.current()

        if token.type != token_type:
            self.error(
                f"attendu {token_type}, obtenu {token.type}",
                token
            )

        return self.advance()

    def skip_newlines(self):
        while self.current().type == "NEWLINE":
            self.advance()

    def parse(self):
        statements = []

        self.skip_newlines()

        while self.current().type != "EOF":
            if self.current().type == "DEDENT":
                self.advance()
                continue

            statements.append(self.parse_statement())

            self.skip_newlines()

        return Program(statements)

    def parse_statement(self):
        token = self.current()

        if token.type != "IDENTIFIER":
            self.error("instruction invalide", token)

        if token.value == "si":
            return self.mark_line(
                self.parse_if(),
                token.position
            )

        if token.value == "tantque":
            return self.mark_line(
                self.parse_while(),
                token.position
            )

        if token.value == "pour":
            return self.mark_line(
                self.parse_for(),
                token.position
            )

        if token.value == "importer":
            return self.mark_line(
                self.parse_import(),
                token.position
            )

        if token.value == "fonction":
            return self.mark_line(
                self.parse_function_definition(),
                token.position
            )

        if token.value == "statique":
            self.advance()
            if self.current().type != "IDENTIFIER" or self.current().value != "fonction":
                self.error("'statique' doit précéder une fonction")
            return self.mark_line(
                self.parse_function_definition(is_static=True),
                token.position
            )
        if token.value == "definir":
            self.advance()
            if self.current().type != "IDENTIFIER" or self.current().value != "propriete":
                self.error("'definir' doit précéder 'propriete'")
            self.advance()
            property_name = self.expect("IDENTIFIER").value
            return self.mark_line(
                self.parse_property_setter(property_name),
                token.position
            )

        if token.value == "propriete":
            self.advance()
            if self.current().type != "IDENTIFIER" or self.current().value != "fonction":
                self.error("'propriete' doit précéder une fonction")
            return self.mark_line(
                self.parse_function_definition(is_property=True),
                token.position
            )

        if token.value == "classe":
            if (
                self.position + 1 < len(self.tokens)
                and self.tokens[self.position + 1].type == "IDENTIFIER"
                and self.tokens[self.position + 1].value == "fonction"
            ):
                self.advance()
                return self.mark_line(
                    self.parse_function_definition(is_classmethod=True),
                    token.position
                )
            return self.mark_line(
                self.parse_class_definition(),
                token.position
            )

        if token.value == "retourner":
            return self.mark_line(
                self.parse_return(),
                token.position
            )

        if token.value == "lever":
            return self.mark_line(
                self.parse_raise(),
                token.position
            )

        if token.value == "interrompre":
            self.advance()

            if self.current().type == "NEWLINE":
                self.advance()

            return BreakStatement(
                line=token.position
            )

        if token.value == "continuer":
            self.advance()

            if self.current().type == "NEWLINE":
                self.advance()

            return ContinueStatement(
                line=token.position
            )

        if token.value == "essayer":
            return self.mark_line(
                self.parse_try(),
                token.position
            )

        if token.value in ("sauf", "enfin"):
            self.error(
                f"'{token.value}' inattendu",
                token
            )

        if token.value == "sinon":
            self.error(
                "'sinon' inattendu",
                token
            )

        next_token = self.tokens[self.position + 1]

        if (
            next_token.type == "DOT"
            and self.position + 3 < len(self.tokens)
            and self.tokens[self.position + 2].type == "IDENTIFIER"
            and self.tokens[self.position + 3].type == "EQUALS"
        ):
            statement = self.parse_attribute_assignment()

        elif next_token.type == "EQUALS":
            statement = self.parse_assignment()

        elif next_token.type == "COMMA":
            statement = self.parse_unpack_assignment()

        elif next_token.type in (
            "PLUS_EQUALS", "MINUS_EQUALS", "STAR_EQUALS",
            "SLASH_EQUALS", "MODULO_EQUALS",
            "DOUBLE_SLASH_EQUALS", "DOUBLE_STAR_EQUALS",
            "LEFT_SHIFT_EQUALS", "RIGHT_SHIFT_EQUALS",
            "AMPERSAND_EQUALS", "PIPE_EQUALS", "CARET_EQUALS",
            "AT_EQUALS",
        ):
            statement = self.parse_compound_assignment()

        elif next_token.type == "LBRACKET":
            statement = self.parse_index_assignment()

        elif next_token.type == "DOT":
            statement = self.parse_expression()

        else:
            statement = self.parse_function_call()

        if self.current().type == "NEWLINE":
            self.advance()

        return self.mark_line(
            statement,
            token.position
        )

    def parse_class_definition(self):
        token = self.expect("IDENTIFIER")
        name = self.expect("IDENTIFIER").value
        base = None

        if self.current().type == "LPAREN":
            self.advance()
            if self.current().type != "RPAREN":
                base = self.parse_expression()
            self.expect("RPAREN")

        self.expect("COLON")
        self.expect("NEWLINE")
        self.expect("INDENT")
        body = []
        self.skip_newlines()

        while self.current().type not in ("DEDENT", "EOF"):
            body.append(self.parse_statement())
            self.skip_newlines()

        if self.current().type == "DEDENT":
            self.advance()

        return ClassDefinition(name, base, body, line=token.position)

    def parse_attribute_assignment(self):
        target = Identifier(self.expect("IDENTIFIER").value)
        self.expect("DOT")
        name = self.expect("IDENTIFIER").value
        self.expect("EQUALS")
        value = self.parse_expression_list()
        return AttributeAssignment(target, name, value)

    def parse_import(self):
        self.expect("IDENTIFIER")

        path = self.parse_expression()

        if self.current().type == "NEWLINE":
            self.advance()

        return ImportStatement(path)

    def parse_function_definition(self, is_static=False, is_property=False, is_classmethod=False):
        self.expect("IDENTIFIER")

        name = self.expect("IDENTIFIER").value

        self.expect("LPAREN")

        parameters = []
        positional_only = []
        positional_or_keyword = []
        keyword_only = []
        vararg = None
        kwarg = None
        keyword_only_mode = False
        positional_default_found = False

        if self.current().type != "RPAREN":
            while True:
                if self.current().type == "SLASH":
                    if not positional_or_keyword or positional_only:
                        self.error("'/' doit suivre des paramètres positionnels")
                    self.advance()
                    positional_only = list(positional_or_keyword)
                    positional_or_keyword.clear()
                    if self.current().type == "RPAREN":
                        break
                    if self.current().type != "COMMA":
                        self.error("une virgule est attendue après '/'")
                    self.advance()
                    continue

                if self.current().type == "STAR":
                    if keyword_only_mode:
                        self.error("un seul séparateur '*' est autorisé")
                    self.advance()
                    keyword_only_mode = True
                    if self.current().type == "IDENTIFIER":
                        vararg = self.advance().value
                    elif self.current().type != "COMMA":
                        self.error("un nom de paramètre est attendu après '*'")
                    if self.current().type == "COMMA":
                        self.advance()
                        if self.current().type == "RPAREN":
                            self.error("aucun paramètre ne suit '*'")
                    elif self.current().type != "RPAREN":
                        self.error("une virgule est attendue après le paramètre étoilé")
                    else:
                        continue
                    continue

                if self.current().type == "DOUBLE_STAR":
                    self.advance()
                    if self.current().type != "IDENTIFIER":
                        self.error("un nom de paramètre est attendu après '**'")
                    kwarg = self.advance().value
                    if self.current().type == "COMMA":
                        self.advance()
                        if self.current().type != "RPAREN":
                            self.error("'**kwargs' doit être le dernier paramètre")
                    elif self.current().type != "RPAREN":
                        self.error("une virgule ou ')' est attendue après '**kwargs'")
                    break

                parameter = self.expect("IDENTIFIER").value
                if parameter in (name for name, _ in parameters):
                    self.error(f"paramètre répété : {parameter}")

                if self.current().type == "COLON":
                    self.advance()
                    self.parse_expression()

                default_value = None
                if self.current().type == "EQUALS":
                    self.advance()
                    default_value = self.parse_expression()

                parameters.append((parameter, default_value))
                if keyword_only_mode:
                    keyword_only.append(parameter)
                else:
                    positional_or_keyword.append(parameter)
                    if default_value is not None:
                        positional_default_found = True
                    elif positional_default_found:
                        self.error(
                            "paramètre positionnel obligatoire après un paramètre avec valeur par défaut"
                        )

                if self.current().type != "COMMA":
                    break
                self.advance()
                if self.current().type == "RPAREN":
                    break

        self.expect("RPAREN")
        if not positional_only:
            positional_only = []
        signature = {
            "positional_only": positional_only,
            "positional_or_keyword": positional_or_keyword,
            "keyword_only": keyword_only,
            "vararg": vararg,
            "kwarg": kwarg,
        }
        self.expect("COLON")
        self.expect("NEWLINE")
        self.expect("INDENT")

        body = []

        self.skip_newlines()

        while self.current().type not in ("DEDENT", "EOF"):
            body.append(self.parse_statement())
            self.skip_newlines()

        if self.current().type == "DEDENT":
            self.advance()

        return FunctionDefinition(
            name,
            parameters,
            body,
            is_static=is_static,
            is_property=is_property,
            is_classmethod=is_classmethod,
            signature=signature
        )

    def parse_property_setter(self, property_name):
        self.expect("LPAREN")
        parameters = []
        default_found = False

        if self.current().type != "RPAREN":
            while True:
                parameter = self.expect("IDENTIFIER").value
                default_value = None
                if self.current().type == "EQUALS":
                    self.advance()
                    default_value = self.parse_expression()
                    default_found = True
                elif default_found:
                    self.error("Paramètre sans valeur par défaut après un paramètre avec valeur par défaut")
                parameters.append((parameter, default_value))
                if self.current().type != "COMMA":
                    break
                self.advance()

        self.expect("RPAREN")
        self.expect("COLON")
        self.expect("NEWLINE")
        self.expect("INDENT")
        body = []
        self.skip_newlines()
        while self.current().type not in ("DEDENT", "EOF"):
            body.append(self.parse_statement())
            self.skip_newlines()
        if self.current().type == "DEDENT":
            self.advance()

        return FunctionDefinition(
            "__set_" + property_name,
            parameters,
            body,
            property_name=property_name
        )

    def parse_return(self):
        token = self.expect("IDENTIFIER")

        if self.current().type in ("NEWLINE", "DEDENT", "EOF"):
            return ReturnStatement(
                None,
                line=token.position
            )

        value = self.parse_expression_list()

        if self.current().type == "NEWLINE":
            self.advance()

        return ReturnStatement(
            value,
            line=token.position
        )

    def parse_raise(self):
        token = self.expect("IDENTIFIER")

        if self.current().type in ("NEWLINE", "DEDENT", "EOF"):
            self.error("'lever' doit être suivi d'une valeur", token)

        value = self.parse_expression()

        if self.current().type == "NEWLINE":
            self.advance()

        return RaiseStatement(
            value,
            line=token.position
        )

    def parse_try(self):
        self.expect("IDENTIFIER")
        self.expect("COLON")
        self.expect("NEWLINE")
        self.expect("INDENT")

        body = []
        self.skip_newlines()

        while self.current().type not in ("DEDENT", "EOF"):
            body.append(self.parse_statement())
            self.skip_newlines()

        if self.current().type == "DEDENT":
            self.advance()

        except_body = None
        except_name = None
        finally_body = None

        if (
            self.current().type == "IDENTIFIER"
            and self.current().value == "sauf"
        ):
            self.advance()

            if self.current().type == "IDENTIFIER":
                except_name = self.current().value
                self.advance()

            self.expect("COLON")
            self.expect("NEWLINE")
            self.expect("INDENT")

            except_body = []
            self.skip_newlines()

            while self.current().type not in ("DEDENT", "EOF"):
                except_body.append(self.parse_statement())
                self.skip_newlines()

            if self.current().type == "DEDENT":
                self.advance()

        if (
            self.current().type == "IDENTIFIER"
            and self.current().value == "enfin"
        ):
            self.advance()
            self.expect("COLON")
            self.expect("NEWLINE")
            self.expect("INDENT")

            finally_body = []
            self.skip_newlines()

            while self.current().type not in ("DEDENT", "EOF"):
                finally_body.append(self.parse_statement())
                self.skip_newlines()

            if self.current().type == "DEDENT":
                self.advance()

        if except_body is None and finally_body is None:
            self.error("'essayer' doit être suivi de 'sauf' ou 'enfin'")

        return TryStatement(
            body,
            except_body,
            except_name,
            finally_body
        )

    def parse_if(self):
        self.expect("IDENTIFIER")

        condition = self.parse_expression()

        self.expect("COLON")
        self.expect("NEWLINE")
        self.expect("INDENT")

        body = []

        self.skip_newlines()

        while self.current().type not in ("DEDENT", "EOF"):
            body.append(self.parse_statement())
            self.skip_newlines()

        if self.current().type == "DEDENT":
            self.advance()

        else_body = None

        if (
            self.current().type == "IDENTIFIER"
            and self.current().value == "sinon"
        ):
            self.advance()

            if (
                self.current().type == "IDENTIFIER"
                and self.current().value == "si"
            ):
                else_body = [
                    self.parse_if()
                ]

                return IfStatement(
                    condition,
                    body,
                    else_body
                )

            self.expect("COLON")
            self.expect("NEWLINE")
            self.expect("INDENT")

            else_body = []

            self.skip_newlines()

            while self.current().type not in ("DEDENT", "EOF"):
                else_body.append(self.parse_statement())
                self.skip_newlines()

            if self.current().type == "DEDENT":
                self.advance()

        return IfStatement(
            condition,
            body,
            else_body
        )

    def parse_while(self):
        self.expect("IDENTIFIER")

        condition = self.parse_expression()

        self.expect("COLON")
        self.expect("NEWLINE")
        self.expect("INDENT")

        body = []

        self.skip_newlines()

        while self.current().type not in ("DEDENT", "EOF"):
            body.append(self.parse_statement())
            self.skip_newlines()

        if self.current().type == "DEDENT":
            self.advance()

        else_body = self.parse_loop_else()
        return WhileStatement(
            condition,
            body,
            else_body
        )

    def parse_for(self):
        self.expect("IDENTIFIER")

        variable = self.parse_target_pattern()
        if self.current().type == "COMMA":
            targets = [variable]
            while self.current().type == "COMMA":
                self.advance()
                if self.current().type == "IDENTIFIER" and self.current().value == "dans":
                    break
                targets.append(self.parse_target_pattern())
            variable = targets

        if (
            self.current().type != "IDENTIFIER"
            or self.current().value != "dans"
        ):
            self.error(
                f"attendu 'dans', obtenu {self.current().value}"
            )

        self.advance()

        iterable = self.parse_expression()

        self.expect("COLON")
        self.expect("NEWLINE")
        self.expect("INDENT")

        body = []

        self.skip_newlines()

        while self.current().type not in ("DEDENT", "EOF"):
            body.append(self.parse_statement())
            self.skip_newlines()

        if self.current().type == "DEDENT":
            self.advance()

        else_body = self.parse_loop_else()
        return ForStatement(
            variable,
            iterable,
            body,
            else_body
        )

    def parse_loop_else(self):
        if self.current().type != "IDENTIFIER" or self.current().value != "sinon":
            return None
        self.advance()
        if self.current().type == "IDENTIFIER" and self.current().value == "si":
            self.error("'sinon si' n'est pas valide après une boucle")
        self.expect("COLON")
        self.expect("NEWLINE")
        self.expect("INDENT")
        body = []
        self.skip_newlines()
        while self.current().type not in ("DEDENT", "EOF"):
            body.append(self.parse_statement())
            self.skip_newlines()
        if self.current().type == "DEDENT":
            self.advance()
        return body

    def parse_assignment(self):
        names = [self.expect("IDENTIFIER").value]
        self.expect("EQUALS")
        while (
            self.current().type == "IDENTIFIER"
            and self.position + 1 < len(self.tokens)
            and self.tokens[self.position + 1].type == "EQUALS"
        ):
            names.append(self.advance().value)
            self.advance()
        value = self.parse_expression_list()
        if len(names) == 1:
            return VariableAssignment(names[0], value)
        return ChainedAssignment(names, value)

    def parse_unpack_assignment(self):
        targets = [self.parse_target_pattern()]
        while self.current().type == "COMMA":
            self.advance()
            if self.current().type in ("EQUALS", "NEWLINE"):
                break
            targets.append(self.parse_target_pattern())
        self.expect("EQUALS")
        value = self.parse_expression_list()
        return UnpackAssignment(targets, value)

    def parse_target_pattern(self):
        if self.current().type == "STAR":
            self.advance()
            if self.current().type != "IDENTIFIER":
                self.error("une cible après '*' doit être un nom de variable")
            return StarredTarget(self.advance().value)

        if self.current().type in ("LPAREN", "LBRACKET"):
            opener = self.advance().type
            closer = "RPAREN" if opener == "LPAREN" else "RBRACKET"
            items = []
            if self.current().type != closer:
                items.append(self.parse_target_pattern())
                while self.current().type == "COMMA":
                    self.advance()
                    if self.current().type == closer:
                        break
                    items.append(self.parse_target_pattern())
            self.expect(closer)
            return items

        return self.expect("IDENTIFIER").value

    def parse_expression_list(self):
        first = self.parse_expression()
        if self.current().type != "COMMA":
            return first

        elements = [first]
        while self.current().type == "COMMA":
            self.advance()
            if self.current().type in ("NEWLINE", "EOF", "RPAREN", "RBRACKET", "RBRACE"):
                break
            elements.append(self.parse_expression())
        return TupleLiteral(elements)

    def parse_compound_assignment(self):
        name = self.expect("IDENTIFIER").value
        token = self.advance()
        operators = {
            "PLUS_EQUALS": "+", "MINUS_EQUALS": "-",
            "STAR_EQUALS": "*", "SLASH_EQUALS": "/",
            "MODULO_EQUALS": "%", "DOUBLE_SLASH_EQUALS": "//",
            "DOUBLE_STAR_EQUALS": "**",
            "LEFT_SHIFT_EQUALS": "<<", "RIGHT_SHIFT_EQUALS": ">>",
            "AMPERSAND_EQUALS": "&", "PIPE_EQUALS": "|", "CARET_EQUALS": "^",
            "AT_EQUALS": "@",
        }
        value = self.parse_expression()
        return CompoundAssignment(name, operators[token.type], value)

    def parse_index_assignment(self):
        target = Identifier(self.expect("IDENTIFIER").value)
        while self.current().type == "LBRACKET":
            self.advance()
            index = self.parse_expression()
            self.expect("RBRACKET")
            target = IndexAccess(target, index)

        token = self.current()
        operators = {
            "PLUS_EQUALS": "+", "MINUS_EQUALS": "-",
            "STAR_EQUALS": "*", "SLASH_EQUALS": "/",
            "MODULO_EQUALS": "%", "DOUBLE_SLASH_EQUALS": "//",
            "DOUBLE_STAR_EQUALS": "**", "LEFT_SHIFT_EQUALS": "<<",
            "RIGHT_SHIFT_EQUALS": ">>", "AMPERSAND_EQUALS": "&",
            "PIPE_EQUALS": "|", "CARET_EQUALS": "^", "AT_EQUALS": "@",
        }
        if token.type in operators:
            self.advance()
            if not isinstance(target, IndexAccess):
                self.error("une affectation augmentée par index attend un index", token)
            return IndexCompoundAssignment(target.target, target.index, operators[token.type], self.parse_expression())
        self.expect("EQUALS")
        if not isinstance(target, IndexAccess):
            self.error("une affectation par index attend un index")
        return IndexAssignment(target.target, target.index, self.parse_expression())

    def parse_function_call(self):
        name = self.expect("IDENTIFIER").value

        self.expect("LPAREN")

        arguments = self.parse_call_arguments()

        self.expect("RPAREN")

        return FunctionCall(
            name,
            arguments
        )

    def parse_call_arguments(self):
        arguments = []
        if self.current().type != "RPAREN":
            while True:
                token = self.current()
                if token.type in ("STAR", "DOUBLE_STAR"):
                    kind = "keyword" if self.advance().type == "DOUBLE_STAR" else "positional"
                    arguments.append(ArgumentExpansion(self.parse_expression(), kind, line=token.position))
                elif self.current().type == "IDENTIFIER" and self.tokens[self.position + 1].type == "EQUALS":
                    name_token = self.advance()
                    self.advance()
                    arguments.append(NamedArgument(name_token.value, self.parse_expression(), line=name_token.position))
                else:
                    arguments.append(self.parse_expression())
                if self.current().type != "COMMA":
                    break
                self.advance()
                if self.current().type == "RPAREN":
                    break
        return arguments

    def parse_expression(self):
        value = self.parse_or()
        if self.current().type == "IDENTIFIER" and self.current().value == "si":
            token = self.advance()
            condition = self.parse_or()
            if self.current().type != "IDENTIFIER" or self.current().value != "sinon":
                self.error("une conditionnelle expression doit contenir 'sinon'")
            self.advance()
            otherwise = self.parse_expression()
            return ConditionalExpression(value, condition, otherwise, line=token.position)
        return value

    def parse_expression_without_conditional(self):
        return self.parse_or()

    def parse_or(self):
        expression = self.parse_and()

        while (
            self.current().type == "IDENTIFIER"
            and self.current().value == "ou"
        ):
            token = self.advance()

            right = self.parse_and()

            expression = LogicalOperation(
                expression,
                "ou",
                right,
                line=token.position
            )

        return expression

    def parse_and(self):
        expression = self.parse_not()

        while (
            self.current().type == "IDENTIFIER"
            and self.current().value == "et"
        ):
            token = self.advance()

            right = self.parse_not()

            expression = LogicalOperation(
                expression,
                "et",
                right,
                line=token.position
            )

        return expression

    def parse_not(self):
        if self.current().type == "IDENTIFIER" and self.current().value == "non":
            token = self.advance()
            return UnaryOperation("non", self.parse_not(), line=token.position)
        return self.parse_comparison()

    def parse_comparison(self):
        operands = [self.parse_bitwise_or()]
        operators = []
        token_line = self.current().position

        token_operators = {
            "EQUALS_EQUALS": "==",
            "NOT_EQUALS": "!=",
            "GREATER": ">",
            "LESS": "<",
            "GREATER_EQUALS": ">=",
            "LESS_EQUALS": "<=",
        }

        while True:
            token = self.current()
            operator = token_operators.get(token.type)

            if operator is None and token.type == "IDENTIFIER":
                if token.value == "est":
                    self.advance()
                    if self.current().type == "IDENTIFIER" and self.current().value == "pas":
                        self.advance()
                        operator = "n'est pas"
                    else:
                        operator = "est"
                elif token.value == "n'est":
                    self.advance()
                    if self.current().type != "IDENTIFIER" or self.current().value != "pas":
                        self.error("attendu pas après n'est")
                    self.advance()
                    operator = "n'est pas"
                elif token.value == "dans":
                    self.advance()
                    operator = "dans"
                elif token.value == "pas":
                    self.advance()
                    if self.current().type != "IDENTIFIER" or self.current().value != "dans":
                        self.error("attendu dans après pas")
                    self.advance()
                    operator = "pas dans"

            elif operator is not None:
                self.advance()

            if operator is None:
                break

            if not operators:
                token_line = token.position
            operators.append(operator)
            operands.append(self.parse_bitwise_or())

        if not operators:
            return operands[0]
        if len(operators) == 1:
            return Comparison(operands[0], operators[0], operands[1], line=token_line)
        return ComparisonChain(operands, operators, line=token_line)

    def parse_bitwise_or(self):
        expression = self.parse_bitwise_xor()
        while self.current().type == "PIPE":
            token = self.advance()
            expression = BinaryOperation(expression, "|", self.parse_bitwise_xor(), line=token.position)
        return expression

    def parse_bitwise_xor(self):
        expression = self.parse_bitwise_and()
        while self.current().type == "CARET":
            token = self.advance()
            expression = BinaryOperation(expression, "^", self.parse_bitwise_and(), line=token.position)
        return expression

    def parse_bitwise_and(self):
        expression = self.parse_shift()
        while self.current().type == "AMPERSAND":
            token = self.advance()
            expression = BinaryOperation(expression, "&", self.parse_shift(), line=token.position)
        return expression

    def parse_shift(self):
        expression = self.parse_addition()
        while self.current().type in ("LEFT_SHIFT", "RIGHT_SHIFT"):
            token = self.advance()
            expression = BinaryOperation(expression, token.value, self.parse_addition(), line=token.position)
        return expression

    def parse_unary(self):
        if self.current().type == "TILDE":
            token = self.advance()
            return UnaryOperation("~", self.parse_unary(), line=token.position)
        if self.current().type == "MINUS":
            token = self.advance()

            operand = self.parse_unary()

            return UnaryOperation(
                "-",
                operand,
                line=token.position
            )

        if self.current().type == "PLUS":
            token = self.advance()

            operand = self.parse_unary()

            return UnaryOperation(
                "+",
                operand,
                line=token.position
            )

        return self.parse_power()

    def parse_addition(self):
        expression = self.parse_multiplication()

        while self.current().type in ("PLUS", "MINUS"):
            token = self.advance()
            right = self.parse_multiplication()

            expression = BinaryOperation(
                expression,
                token.value,
                right,
                line=token.position
            )

        return expression

    def parse_multiplication(self):
        expression = self.parse_unary()

        while self.current().type in ("STAR", "SLASH", "DOUBLE_SLASH", "MODULO", "AT"):
            token = self.advance()
            right = self.parse_unary()

            expression = BinaryOperation(
                expression,
                token.value,
                right,
                line=token.position
            )

        return expression

    def parse_power(self):
        expression = self.parse_primary()

        if self.current().type == "DOUBLE_STAR":
            token = self.advance()
            right = self.parse_unary()

            expression = BinaryOperation(
                expression,
                token.value,
                right,
                line=token.position
            )

        return expression

    def parse_primary(self):
        token = self.current()

        if token.type == "STAR":
            self.advance()
            return DisplayExpansion(self.parse_expression(), line=token.position)

        if token.type == "STRING":
            self.advance()

            expression = StringLiteral(
                token.value,
                line=token.position
            )

            return self.parse_postfix(expression)

        if token.type == "BYTES":
            self.advance()
            return self.parse_postfix(BytesLiteral(token.value, line=token.position))

        if token.type == "FSTRING":
            self.advance()
            expression = self.parse_formatted_string(token)
            return self.parse_postfix(expression)

        if token.type == "NUMBER":
            self.advance()
            literal = token.value.replace("_", "")
            try:
                if literal[-1:] in ("j", "J"):
                    value = complex(literal)
                elif literal.lower().startswith(("0x", "0o", "0b")):
                    value = int(literal, 0)
                elif (
                    literal.isdigit()
                    and len(literal) > 1
                    and literal.startswith("0")
                    and any(digit != "0" for digit in literal)
                ):
                    raise ValueError("leading zeros in decimal integer literals are not permitted")
                elif any(character in literal.lower() for character in (".", "e")):
                    value = float(literal)
                else:
                    value = int(literal, 10)
            except (ValueError, OverflowError) as error:
                raise SyntaxError(
                    f"Littéral numérique invalide à la ligne {token.position}"
                ) from error

            expression = NumberLiteral(
                value,
                line=token.position
            )

            return self.parse_postfix(expression)

        if token.type == "IDENTIFIER":
            self.advance()

            if token.value == "vrai":
                expression = BooleanLiteral(
                    True,
                    line=token.position
                )

            elif token.value == "faux":
                expression = BooleanLiteral(
                    False,
                    line=token.position
                )

            elif token.value == "nul":
                expression = NullLiteral(
                    line=token.position
                )

            elif token.value == "anonyme" and self.current().type == "LPAREN":
                self.advance()
                parameters = []
                if self.current().type != "RPAREN":
                    while True:
                        parameters.append(self.expect("IDENTIFIER").value)
                        if self.current().type != "COMMA":
                            break
                        self.advance()
                self.expect("RPAREN")
                self.expect("COLON")
                body = self.parse_expression()
                expression = LambdaExpression(
                    parameters,
                    body,
                    line=token.position
                )

            elif self.current().type == "LPAREN":
                self.advance()
                arguments = self.parse_call_arguments()
                self.expect("RPAREN")

                expression = FunctionCall(
                    token.value,
                    arguments,
                    line=token.position
                )

            else:
                expression = Identifier(
                    token.value,
                    line=token.position
                )

            return self.parse_postfix(expression)

        if token.type == "LBRACKET":
            expression = self.parse_list()
            return self.parse_postfix(expression)

        if token.type == "LBRACE":
            expression = self.parse_dict()
            return self.parse_postfix(expression)

        if token.type == "LPAREN":
            self.advance()

            if self.current().type == "RPAREN":
                self.advance()
                expression = TupleLiteral(
                    [],
                    line=token.position
                )
                return self.parse_postfix(expression)

            first = self.parse_expression()

            if self.current().type == "COMMA":
                elements = [first]

                while self.current().type == "COMMA":
                    self.advance()

                    if self.current().type == "RPAREN":
                        break

                    elements.append(self.parse_expression())

                self.expect("RPAREN")
                expression = TupleLiteral(
                    elements,
                    line=token.position
                )
            else:
                self.expect("RPAREN")
                expression = first

            return self.parse_postfix(expression)

        self.error(
            "expression invalide",
            token
        )

    def parse_formatted_string(self, token):
        text = token.value
        parts = []
        literal = []
        index = 0
        while index < len(text):
            if text.startswith("{{", index):
                literal.append("{")
                index += 2
                continue
            if text.startswith("}}", index):
                literal.append("}")
                index += 2
                continue
            if text[index] == "}":
                self.error("accolade fermante isolée dans une chaîne formatée", token)
            if text[index] != "{":
                literal.append(text[index])
                index += 1
                continue

            if literal:
                parts.append(("literal", "".join(literal), None, None))
                literal = []
            start = index + 1
            index = start
            depth = 0
            quote = None
            escaped = False
            while index < len(text):
                char = text[index]
                if quote:
                    if escaped:
                        escaped = False
                    elif char == "\\":
                        escaped = True
                    elif char == quote:
                        quote = None
                elif char in "'\"":
                    quote = char
                elif char in "([":
                    depth += 1
                elif char in ")]":
                    depth -= 1
                elif char == "}" and depth == 0:
                    break
                index += 1
            if index >= len(text):
                self.error("champ non terminé dans une chaîne formatée", token)
            field = text[start:index].strip()
            if not field:
                self.error("champ vide dans une chaîne formatée", token)
            conversion = None
            format_spec = None
            split = self.find_fstring_suffix(field)
            if split is not None:
                field, suffix_type, suffix_value = field[:split[0]], field[split[1]], field[split[1] + 1:]
                if suffix_type == "!":
                    if not suffix_value or suffix_value[0] not in "sra":
                        self.error("conversion de chaîne formatée inconnue", token)
                    conversion = suffix_value[0]
                    if len(suffix_value) > 1:
                        if suffix_value[1] != ":":
                            self.error("format de champ invalide", token)
                        format_spec = suffix_value[2:]
                else:
                    format_spec = suffix_value
            try:
                nested = Parser(Lexer(field).tokenize())
                value_node = nested.parse_expression()
                while nested.current().type == "NEWLINE":
                    nested.advance()
                if nested.current().type != "EOF":
                    self.error("expression invalide dans une chaîne formatée", token)
            except SyntaxError as error:
                self.error(f"expression invalide dans une chaîne formatée : {error}", token)
            parts.append(("expression", value_node, conversion, format_spec))
            index += 1
        if literal:
            parts.append(("literal", "".join(literal), None, None))
        return FormattedString(parts, line=token.position)

    @staticmethod
    def find_fstring_suffix(field):
        depth = 0
        quote = None
        escaped = False
        for index, char in enumerate(field):
            if quote:
                if escaped:
                    escaped = False
                elif char == "\\":
                    escaped = True
                elif char == quote:
                    quote = None
            elif char in "'\"":
                quote = char
            elif char in "([":
                depth += 1
            elif char in ")]":
                depth -= 1
            elif depth == 0 and char in "!:":
                return index, index
        return None

    def parse_postfix(self, expression):
        while True:
            if self.current().type == "LBRACKET":
                token = self.advance()

                if self.current().type == "COLON":
                    start = None
                    self.advance()

                    if self.current().type not in ("COLON", "RBRACKET"):
                        end = self.parse_expression()
                    else:
                        end = None

                    if self.current().type == "COLON":
                        self.advance()

                        if self.current().type != "RBRACKET":
                            step = self.parse_expression()
                        else:
                            step = None
                    else:
                        step = None

                    self.expect("RBRACKET")

                    expression = SliceAccess(
                        expression,
                        start,
                        end,
                        step,
                        line=token.position
                    )

                    continue

                index = self.parse_expression()

                if self.current().type == "COLON":
                    start = index
                    self.advance()

                    if self.current().type not in ("COLON", "RBRACKET"):
                        end = self.parse_expression()
                    else:
                        end = None

                    if self.current().type == "COLON":
                        self.advance()

                        if self.current().type != "RBRACKET":
                            step = self.parse_expression()
                        else:
                            step = None
                    else:
                        step = None

                    self.expect("RBRACKET")

                    expression = SliceAccess(
                        expression,
                        start,
                        end,
                        step,
                        line=token.position
                    )

                    continue

                self.expect("RBRACKET")

                expression = IndexAccess(
                    expression,
                    index,
                    line=token.position
                )

                continue

            if self.current().type == "DOT":
                token = self.advance()
                name = self.expect("IDENTIFIER").value

                if self.current().type == "LPAREN":
                    self.advance()
                    arguments = self.parse_call_arguments()
                    self.expect("RPAREN")
                    expression = MethodCall(expression, name, arguments, line=token.position)
                else:
                    expression = AttributeAccess(expression, name, line=token.position)

                continue

            break

        return expression

    def parse_index_access(self, expression):
        return self.parse_postfix(expression)

    def parse_list(self):
        token = self.expect("LBRACKET")

        elements = []

        self.skip_newlines()

        if self.current().type == "RBRACKET":
            self.advance()
            return ListLiteral(
                elements,
                line=token.position
            )

        element = self.parse_expression()
        self.skip_newlines()

        if (
            self.current().type == "IDENTIFIER"
            and self.current().value == "pour"
        ):
            clauses = self.parse_comprehension_clauses()
            variable, iterable, condition = clauses[0]
            self.expect("RBRACKET")

            return ListComprehension(
                element,
                variable,
                iterable,
                condition,
                line=token.position,
                clauses=clauses
            )

        elements.append(element)

        while self.current().type == "COMMA":
            self.advance()
            self.skip_newlines()

            if self.current().type == "RBRACKET":
                break

            elements.append(self.parse_expression())
            self.skip_newlines()

        self.expect("RBRACKET")

        return ListLiteral(
            elements,
            line=token.position
        )

    def parse_dict(self):
        token = self.expect("LBRACE")
        self.skip_newlines()
        if self.current().type == "RBRACE":
            self.advance()
            return DictLiteral([], line=token.position)

        is_dict = self.current().type == "DOUBLE_STAR"
        entries = []
        elements = []
        if is_dict:
            self.advance()
            entries.append(MappingExpansion(self.parse_expression(), line=token.position))
        else:
            first = self.parse_expression()
            self.skip_newlines()
            if self.current().type == "COLON":
                is_dict = True
                self.advance()
                self.skip_newlines()
                value = self.parse_expression()
                self.skip_newlines()
                if self.current().type == "IDENTIFIER" and self.current().value == "pour":
                    clauses = self.parse_comprehension_clauses()
                    variable, iterable, condition = clauses[0]
                    self.expect("RBRACE")
                    return DictComprehension(first, value, variable, iterable, condition,
                                             line=token.position, clauses=clauses)
                entries.append((first, value))
            elif self.current().type == "IDENTIFIER" and self.current().value == "pour":
                clauses = self.parse_comprehension_clauses()
                variable, iterable, condition = clauses[0]
                self.expect("RBRACE")
                return SetComprehension(first, variable, iterable, condition,
                                        line=token.position, clauses=clauses)
            else:
                elements.append(first)

        while self.current().type == "COMMA":
            self.advance()
            self.skip_newlines()
            if self.current().type == "RBRACE":
                break
            if self.current().type == "DOUBLE_STAR":
                if not is_dict:
                    self.error("'**' ne peut apparaître que dans un dictionnaire")
                token_expansion = self.advance()
                entries.append(MappingExpansion(self.parse_expression(), line=token_expansion.position))
            elif is_dict:
                key = self.parse_expression()
                self.skip_newlines()
                self.expect("COLON")
                self.skip_newlines()
                entries.append((key, self.parse_expression()))
            else:
                elements.append(self.parse_expression())
            self.skip_newlines()

        self.expect("RBRACE")
        if is_dict:
            return DictLiteral(entries, line=token.position)
        return SetLiteral(elements, line=token.position)
    def parse_comprehension_clauses(self):
        clauses = []
        while self.current().type == "IDENTIFIER" and self.current().value == "pour":
            self.advance()
            target = self.parse_target_pattern()
            if self.current().type == "COMMA":
                targets = [target]
                while self.current().type == "COMMA":
                    self.advance()
                    if self.current().type == "IDENTIFIER" and self.current().value == "dans":
                        break
                    targets.append(self.parse_target_pattern())
                target = targets
            if self.current().type != "IDENTIFIER" or self.current().value != "dans":
                self.error(f"attendu 'dans', obtenu {self.current().value}")
            self.advance()
            iterable = self.parse_expression_without_conditional()
            conditions = []
            while self.current().type == "IDENTIFIER" and self.current().value == "si":
                self.advance()
                conditions.append(self.parse_or())
            clauses.append((target, iterable, conditions))
        if not clauses:
            self.error("une compréhension doit contenir 'pour'")
        return clauses
