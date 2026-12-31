import unittest
from pyq.interpreter import Interpreter, PyQRuntimeError
from pyq.lexer import Lexer
from pyq.parser import Parser

class FunctionSignatureTests(unittest.TestCase):
    def run_source(self, source):
        interpreter = Interpreter()
        program = Parser(Lexer(source).tokenize()).parse()
        return interpreter.execute(program), interpreter

    def test_full_signature_binding(self):
        _, interpreter = self.run_source(
            "fonction f(a, /, b=2, *args, c, d=4, **options):\n"
            "    retourner (a, b, args, c, d, options)\n"
            "resultat = f(1, 3, 5, 6, c=7, x=8)\n"
        )
        self.assertEqual(interpreter.environment.get("resultat"), (1, 3, (5, 6), 7, 4, {"x": 8}))

    def test_keyword_only_defaults(self):
        _, interpreter = self.run_source(
            "fonction f(*, requis, option=9):\n"
            "    retourner (requis, option)\n"
            "resultat = f(requis=3)\n"
        )
        self.assertEqual(interpreter.environment.get("resultat"), (3, 9))

    def test_positional_only_rejects_keyword(self):
        with self.assertRaises(PyQRuntimeError):
            self.run_source("fonction f(a, /):\n    retourner a\nf(a=2)\n")

    def test_required_keyword_only(self):
        with self.assertRaises(PyQRuntimeError):
            self.run_source("fonction f(*, a):\n    retourner a\nf()\n")

if __name__ == "__main__":
    unittest.main()

