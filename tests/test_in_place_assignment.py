import contextlib
import io
import unittest
from pyq.interpreter import Interpreter
from pyq.lexer import Lexer
from pyq.parser import Parser

class InPlaceAssignmentTests(unittest.TestCase):
    def run_source(self, source):
        output=io.StringIO()
        interpreter=Interpreter()
        with contextlib.redirect_stdout(output):
            interpreter.execute(Parser(Lexer(source).tokenize()).parse())
        return output.getvalue().splitlines(), interpreter

    def test_list_addition_assignment_mutates_alias(self):
        lines, interpreter=self.run_source("a = [1]\nb = a\na += [2]\nafficher(b)\nafficher(a est b)\n")
        self.assertEqual(lines,["[1, 2]","vrai"])
        self.assertIs(interpreter.environment.get("a"),interpreter.environment.get("b"))

    def test_list_multiplication_assignment_mutates_alias(self):
        lines, _=self.run_source("a = [1, 2]\nb = a\na *= 2\nafficher(b)\n")
        self.assertEqual(lines,["[1, 2, 1, 2]"])

    def test_dict_union_assignment_mutates_alias(self):
        lines, _=self.run_source("a = {\"x\": 1}\nb = a\na |= {\"y\": 2}\nafficher(b)\n")
        self.assertEqual(lines,["{x: 1, y: 2}"])

if __name__ == "__main__": unittest.main()
