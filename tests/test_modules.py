import contextlib
import io
import tempfile
import unittest
from pathlib import Path

from pyq.interpreter import Interpreter, PyQRuntimeError
from pyq.lexer import Lexer
from pyq.parser import Parser


class ModuleIntegrationTests(unittest.TestCase):
    def execute_source(self, source, directory):
        output = io.StringIO()
        interpreter = Interpreter(base_dir=directory)
        program = Parser(Lexer(source).tokenize()).parse()
        with contextlib.redirect_stdout(output):
            interpreter.execute(program)
        return output.getvalue().splitlines()

    def test_import_exposes_module_values_and_functions_once(self):
        with tempfile.TemporaryDirectory() as directory:
            Path(directory, "outils.pyq").write_text(
                'afficher("module chargé")\n'
                'message = "bonjour"\n'
                'fonction saluer(nom):\n'
                '    retourner message + " " + nom\n',
                encoding="utf-8",
            )
            result = self.execute_source(
                'importer "outils.pyq"\n'
                'importer "outils.pyq"\n'
                'afficher(saluer("PyQ"))\n',
                directory,
            )
        self.assertEqual(result, ["module chargé", "bonjour PyQ"])

    def test_nested_import_resolves_from_importing_module_directory(self):
        with tempfile.TemporaryDirectory() as directory:
            Path(directory, "commun.pyq").write_text("valeur = 21\n", encoding="utf-8")
            Path(directory, "principal.pyq").write_text(
                'importer "commun.pyq"\n'
                'fonction doubler():\n'
                '    retourner valeur * 2\n',
                encoding="utf-8",
            )
            result = self.execute_source(
                'importer "principal.pyq"\nafficher(doubler())\n',
                directory,
            )
        self.assertEqual(result, ["42"])

    def test_missing_module_has_a_pyq_error(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaisesRegex(PyQRuntimeError, "Module introuvable"):
                self.execute_source('importer "absent.pyq"\n', directory)

    def test_runtime_error_inside_module_keeps_pyq_error(self):
        with tempfile.TemporaryDirectory() as directory:
            Path(directory, "cassé.pyq").write_text("afficher(inconnue)\n", encoding="utf-8")
            with self.assertRaises(PyQRuntimeError):
                self.execute_source('importer "cassé.pyq"\n', directory)


if __name__ == "__main__":
    unittest.main()
