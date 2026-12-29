import contextlib
import io
import unittest
from pyq.interpreter import Interpreter
from pyq.lexer import Lexer
from pyq.parser import Parser

class FormattedStringTests(unittest.TestCase):
    def run_source(self, source):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            Interpreter().execute(Parser(Lexer(source).tokenize()).parse())
        return output.getvalue().splitlines()

    def test_expression_fields_and_escaped_braces(self):
        self.assertEqual(self.run_source('nom = "Ada"\nafficher(f"Bonjour {nom}, {{PyQ}}")\n'), ["Bonjour Ada, {PyQ}"])

    def test_arithmetic_and_format_spec(self):
        self.assertEqual(self.run_source('valeur = 7\nafficher(f"{valeur * 3:04d}")\n'), ["0021"])

    def test_conversions(self):
        self.assertEqual(self.run_source('nom = "Ada"\nafficher(f"{nom!r}")\n'), ["'Ada'"])

    def test_unclosed_field_is_syntax_error(self):
        with self.assertRaisesRegex(SyntaxError, "non terminé"):
            Parser(Lexer('afficher(f"{1")').tokenize()).parse()

if __name__ == "__main__":
    unittest.main()
