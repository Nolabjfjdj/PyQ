import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "exemples"

# These files are intentionally written to demonstrate uncaught PyQ errors.
EXPECTED_FAILURES = {
    "arguments_nommes_erreurs.pyq",
    "erreurs.pyq",
    "fichiers_erreur.pyq",
}


class ExampleProgramsTests(unittest.TestCase):
    def test_all_examples_run_with_the_documented_result(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            examples_copy = Path(temporary_directory) / "exemples"
            shutil.copytree(EXAMPLES, examples_copy)

            for example in sorted(examples_copy.glob("*.pyq")):
                with self.subTest(example=example.name):
                    result = subprocess.run(
                        [sys.executable, str(ROOT / "pyq.py"), str(example)],
                        input="PyQ test\n" if example.name == "demander.pyq" else None,
                        text=True,
                        capture_output=True,
                        timeout=10,
                        cwd=temporary_directory,
                    )
                    expected_to_fail = example.name in EXPECTED_FAILURES
                    self.assertEqual(
                        result.returncode == 0,
                        not expected_to_fail,
                        msg=(
                            f"{example.name} returned {result.returncode}.\n"
                            f"stdout:\n{result.stdout}\nstderr:\n{result.stderr}"
                        ),
                    )
                    self.assertNotIn(
                        "Traceback (most recent call last):",
                        result.stderr,
                        msg=f"{example.name} leaked a Python traceback: {result.stderr}",
                    )


if __name__ == "__main__":
    unittest.main()
