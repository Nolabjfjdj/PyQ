import unittest
from pyq.interpreter import Interpreter
from pyq.lexer import Lexer
from pyq.parser import Parser

class CallUnpackingTests(unittest.TestCase):
    def run_source(self, source):
        interpreter = Interpreter()
        interpreter.execute(Parser(Lexer(source).tokenize()).parse())
        return interpreter.environment

    def test_starred_positional_arguments(self):
        env = self.run_source(
            "fonction additionner(a, b, c):\n"
            "    retourner a + b + c\n"
            "valeurs = [2, 3]\n"
            "resultat = additionner(1, *valeurs)\n"
        )
        self.assertEqual(env.get("resultat"), 6)

    def test_double_star_keyword_arguments(self):
        env = self.run_source(
            "fonction assembler(gauche, droite=\"!\"):\n"
            "    retourner gauche + droite\n"
            "options = {\"gauche\": \"Py\", \"droite\": \"Q\"}\n"
            "resultat = assembler(**options)\n"
        )
        self.assertEqual(env.get("resultat"), "PyQ")

    def test_positional_and_keyword_expansion_combined(self):
        env = self.run_source(
            "fonction f(a, b, c):\n"
            "    retourner (a, b, c)\n"
            "positionnels = [1]\n"
            "nommes = {\"c\": 3}\n"
            "resultat = f(*positionnels, b=2, **nommes)\n"
        )
        self.assertEqual(env.get("resultat"), (1, 2, 3))

if __name__ == "__main__":
    unittest.main()

