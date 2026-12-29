"""Distinct PyInstaller entry point; avoids colliding with the pyq package."""

# Explicit top-level imports make the full runtime graph visible to PyInstaller.
from pyq.interpreter import Interpreter, PyQRuntimeError  # noqa: F401
from pyq.lexer import Lexer  # noqa: F401
from pyq.parser import Parser  # noqa: F401
from pyq.cli import main


if __name__ == "__main__":
    raise SystemExit(main())
