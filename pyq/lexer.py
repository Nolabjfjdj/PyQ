"""Lexer for PyQ source code.

The lexer keeps Python-like indentation and token boundaries while leaving
keyword translation and all syntax decisions to PyQ's own parser.
"""

import re


class Token:
    def __init__(self, type, value=None, position=0):
        self.type = type
        self.value = value
        self.position = position

    def __repr__(self):
        return f"Token({self.type!r}, {self.value!r}, {self.position})"


class Lexer:
    _number_pattern = re.compile(
        r"""
        (?:
            0[xX](?:_?[0-9a-fA-F])+
          | 0[bB](?:_?[01])+
          | 0[oO](?:_?[0-7])+
          | (?:
                (?:[0-9](?:_?[0-9])*)(?:\.(?:[0-9](?:_?[0-9])*)?)?
              | \.(?:[0-9](?:_?[0-9])*)
            )
            (?:[eE][+-]?[0-9](?:_?[0-9])*)?
        )
        [jJ]?
        """,
        re.VERBOSE,
    )
    _prefixes = {"r", "u", "b", "f", "br", "rb", "fr", "rf"}
    _operators = (
        ("**=", "DOUBLE_STAR_EQUALS"),
        ("//=", "DOUBLE_SLASH_EQUALS"),
        ("<<=", "LEFT_SHIFT_EQUALS"),
        (">>=", "RIGHT_SHIFT_EQUALS"),
        ("<<", "LEFT_SHIFT"),
        (">>", "RIGHT_SHIFT"),
        ("**", "DOUBLE_STAR"),
        ("//", "DOUBLE_SLASH"),
        ("+=", "PLUS_EQUALS"),
        ("-=", "MINUS_EQUALS"),
        ("*=", "STAR_EQUALS"),
        ("/=", "SLASH_EQUALS"),
        ("%=", "MODULO_EQUALS"),
        ("@=", "AT_EQUALS"),
        ("&=", "AMPERSAND_EQUALS"),
        ("|=", "PIPE_EQUALS"),
        ("^=", "CARET_EQUALS"),
        ("==", "EQUALS_EQUALS"),
        ("!=", "NOT_EQUALS"),
        (">=", "GREATER_EQUALS"),
        ("<=", "LESS_EQUALS"),
        (":=", "WALRUS"),
        ("->", "ARROW"),
    )
    _single_tokens = {
        "=": "EQUALS",
        ">": "GREATER",
        "<": "LESS",
        "+": "PLUS",
        "-": "MINUS",
        "*": "STAR",
        "/": "SLASH",
        "%": "MODULO",
        "@": "AT",
        "&": "AMPERSAND",
        "|": "PIPE",
        "^": "CARET",
        "~": "TILDE",
        ":": "COLON",
        "(": "LPAREN",
        ")": "RPAREN",
        "[": "LBRACKET",
        "]": "RBRACKET",
        "{": "LBRACE",
        "}": "RBRACE",
        ",": "COMMA",
        ";": "SEMICOLON",
        ".": "DOT",
    }

    def __init__(self, source):
        self.source = source
        self.tokens = []
        self.indentation_stack = [0]
        self.bracket_stack = []

    @property
    def bracket_depth(self):
        return len(self.bracket_stack)

    def tokenize(self):
        lines = self.source.splitlines()
        triple_quote = None
        triple_value = []
        triple_start_line = 1
        triple_prefix = ""

        for line_number, raw_line in enumerate(lines, start=1):
            if triple_quote is not None:
                end = self._find_string_end(raw_line, 0, triple_quote, "r" in triple_prefix)
                if end is None:
                    triple_value.append(raw_line + "\n")
                    continue
                end_index, value = end
                triple_value.append(value)
                kind = "FSTRING" if "f" in triple_prefix else "BYTES" if "b" in triple_prefix else "STRING"
                if kind == "BYTES":
                    try:
                        value = "".join(triple_value).encode("ascii")
                    except UnicodeEncodeError as error:
                        raise SyntaxError("Une chaîne d'octets ne peut contenir que des caractères ASCII") from error
                    triple_value = []
                self.tokens.append(Token(kind, value if kind == "BYTES" else "".join(triple_value), triple_start_line))
                triple_quote = None
                triple_value = []
                raw_line = raw_line[end_index:]
                if not raw_line:
                    self.tokens.append(Token("NEWLINE", position=line_number))
                    continue

            indentation, indentation_chars = self._indentation(raw_line, line_number)
            line = raw_line[indentation_chars:]
            stripped = line.strip()
            if not stripped or line.lstrip().startswith("#"):
                if self.bracket_depth == 0:
                    self.tokens.append(Token("NEWLINE", position=line_number))
                continue

            if self.bracket_depth == 0:
                current = self.indentation_stack[-1]
                if indentation > current:
                    self.indentation_stack.append(indentation)
                    self.tokens.append(Token("INDENT", position=line_number))
                elif indentation < current:
                    while indentation < self.indentation_stack[-1]:
                        self.indentation_stack.pop()
                        self.tokens.append(Token("DEDENT", position=line_number))
                    if indentation != self.indentation_stack[-1]:
                        raise SyntaxError(f"Indentation invalide à la ligne {line_number}")

            triple = self.tokenize_line(line, line_number)
            if triple is not None:
                triple_quote, triple_prefix, triple_value = triple
                triple_start_line = line_number
                continue

            if self.bracket_depth == 0:
                self.tokens.append(Token("NEWLINE", position=line_number))

        if triple_quote is not None:
            raise SyntaxError(f"Chaîne triple non terminée à la ligne {triple_start_line}")

        while len(self.indentation_stack) > 1:
            self.indentation_stack.pop()
            self.tokens.append(Token("DEDENT", position=len(lines) + 1))

        if self.bracket_stack:
            opener, line_number = self.bracket_stack[-1]
            raise SyntaxError(
                f"Délimiteur '{opener}' non fermé depuis la ligne {line_number}"
            )

        self.tokens.append(Token("EOF", position=len(lines) + 1))
        return self.tokens

    @staticmethod
    def _indentation(line, line_number):
        width = 0
        consumed = 0
        for char in line:
            if char == " ":
                width += 1
            elif char == "\t":
                width = (width // 8 + 1) * 8
            elif char == "\f":
                width = 0
            else:
                break
            consumed += 1
        return width, consumed

    def _find_string_end(self, line, index, quote, raw):
        value = []
        while index < len(line):
            if line.startswith(quote, index):
                return index + len(quote), "".join(value)
            char = line[index]
            if char == "\\" and not raw:
                if index + 1 >= len(line):
                    value.append("\\")
                    index += 1
                    continue
                escape = line[index + 1]
                if escape == "\n":
                    index += 2
                    continue
                value.append(self._decode_escape(escape, line[index + 2:index + 10]))
                index += 2 + self._escape_length(escape, line[index + 2:])
                continue
            value.append(char)
            index += 1
        return None

    @staticmethod
    def _escape_length(escape, tail):
        if escape in ("x", "u", "U"):
            count = {"x": 2, "u": 4, "U": 8}[escape]
            return min(count, len(tail))
        if escape in "01234567":
            count = 0
            for char in tail[:2]:
                if char not in "01234567":
                    break
                count += 1
            return count
        return 0

    @staticmethod
    def _decode_escape(escape, tail):
        escapes = {
            "\\": "\\",
            "'": "'",
            '"': '"',
            "a": "\a",
            "b": "\b",
            "f": "\f",
            "n": "\n",
            "r": "\r",
            "t": "\t",
            "v": "\v",
        }
        if escape in escapes:
            return escapes[escape]
        if escape == "x":
            digits = tail[:2]
            if len(digits) != 2 or not all(c in "0123456789abcdefABCDEF" for c in digits):
                raise SyntaxError("Séquence d'échappement hexadécimale invalide")
            return chr(int(digits, 16))
        if escape in ("u", "U"):
            length = 4 if escape == "u" else 8
            digits = tail[:length]
            if len(digits) != length or not all(c in "0123456789abcdefABCDEF" for c in digits):
                raise SyntaxError("Séquence d'échappement Unicode invalide")
            try:
                return chr(int(digits, 16))
            except ValueError as error:
                raise SyntaxError("Point de code Unicode invalide") from error
        if escape in "01234567":
            return chr(int(escape, 8))
        if escape in "N":
            raise SyntaxError("Les noms Unicode \\N ne sont pas encore pris en charge")
        # Python preserves unknown escapes and emits a warning. Keep the slash.
        return "\\" + escape

    def tokenize_line(self, line, line_number):
        i = 0
        while i < len(line):
            char = line[i]
            if char in " \t\f":
                i += 1
                continue
            if char == "#":
                break

            if line.startswith("n'est", i) and (
                i + 5 == len(line)
                or not (line[i + 5].isalnum() or line[i + 5] == "_")
            ):
                self.tokens.append(Token("IDENTIFIER", "n'est", line_number))
                i += 5
                continue

            prefix = ""
            quote_index = i
            if char.isalpha() and char.lower() in "rufb":
                j = i
                while j < len(line) and line[j].isalpha() and j - i < 2:
                    j += 1
                candidate = line[i:j].lower()
                if candidate in self._prefixes and j < len(line) and line[j] in "'\"":
                    prefix = candidate
                    quote_index = j

            if line[quote_index] in "'\"":
                quote_char = line[quote_index]
                quote = quote_char * 3 if line.startswith(quote_char * 3, quote_index) else quote_char
                start = quote_index + len(quote)
                end = self._find_string_end(line, start, quote, "r" in prefix)
                if end is None:
                    if len(quote) == 3:
                        return quote, prefix, [line[start:] + "\n"]
                    raise SyntaxError(f"Chaîne non terminée à la ligne {line_number}")
                end_index, value = end
                kind = "FSTRING" if "f" in prefix else "STRING"
                if "b" in prefix:
                    kind = "BYTES"
                    try:
                        value = value.encode("ascii")
                    except UnicodeEncodeError as error:
                        raise SyntaxError("Une chaîne d'octets ne peut contenir que des caractères ASCII") from error
                self.tokens.append(Token(kind, value, line_number))
                i = end_index
                continue

            match = self._number_pattern.match(line, i)
            if match:
                value = match.group(0)
                if i + len(value) < len(line) and (line[i + len(value)].isalnum() or line[i + len(value)] == "_"):
                    raise SyntaxError(f"Littéral numérique invalide à la ligne {line_number}")
                self.tokens.append(Token("NUMBER", value, line_number))
                i += len(value)
                continue

            if char.isalpha() or char == "_":
                start = i
                i += 1
                while i < len(line) and (line[i].isalnum() or line[i] == "_"):
                    i += 1
                self.tokens.append(Token("IDENTIFIER", line[start:i], line_number))
                continue

            operator = next(
                ((text, token_type) for text, token_type in self._operators if line.startswith(text, i)),
                None,
            )
            if operator:
                text, token_type = operator
                self.tokens.append(Token(token_type, text, line_number))
                i += len(text)
                continue

            token_type = self._single_tokens.get(char)
            if token_type:
                self.tokens.append(Token(token_type, char, line_number))
                if char in "([{":
                    self.bracket_stack.append((char, line_number))
                elif char in ")]}":
                    expected = {")": "(", "]": "[", "}": "{"}[char]
                    if not self.bracket_stack or self.bracket_stack[-1][0] != expected:
                        raise SyntaxError(f"Délimiteur fermant '{char}' inattendu à la ligne {line_number}")
                    self.bracket_stack.pop()
                i += 1
                continue

            if char == "\\" and i + 1 == len(line):
                return None
            raise SyntaxError(f"Caractère inattendu '{char}' à la ligne {line_number}")
        return None
