import contextlib
import io
import tempfile
import unittest
from pathlib import Path

from pyq.cli import main


class CliBehaviorTests(unittest.TestCase):
    def test_no_arguments_prints_help_and_returns_usage_code(self):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            status = main([])
        self.assertEqual(status, 2)
        self.assertIn("usage:", output.getvalue())

    def test_missing_file_returns_error_without_python_traceback(self):
        error_output = io.StringIO()
        with contextlib.redirect_stderr(error_output):
            status = main(["fichier-inexistant.pyq"])
        self.assertEqual(status, 1)
        self.assertIn("Impossible de lire", error_output.getvalue())
        self.assertNotIn("Traceback", error_output.getvalue())

    def test_valid_file_runs_and_returns_zero(self):
        with tempfile.TemporaryDirectory() as directory:
            script = Path(directory, "programme.pyq")
            script.write_text('afficher("OK")\n', encoding="utf-8")
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                status = main([str(script)])
        self.assertEqual(status, 0)
        self.assertEqual(output.getvalue().splitlines(), ["OK"])

    def test_runtime_error_returns_one_with_line_number(self):
        with tempfile.TemporaryDirectory() as directory:
            script = Path(directory, "erreur.pyq")
            script.write_text("afficher(1)\nafficher(inconnue)\n", encoding="utf-8")
            error_output = io.StringIO()
            with contextlib.redirect_stderr(error_output):
                status = main([str(script)])
        self.assertEqual(status, 1)
        self.assertIn("ligne 2", error_output.getvalue())
        self.assertNotIn("Traceback", error_output.getvalue())


if __name__ == "__main__":
    unittest.main()
