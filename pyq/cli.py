"""Command-line interface for the PyQ language."""

import argparse
import sys
from pathlib import Path

from . import __version__
from .interpreter import Interpreter, PyQRuntimeError
from .lexer import Lexer
from .parser import Parser


def run_file(filename):
    path = Path(filename).expanduser().resolve()
    try:
        source = path.read_text(encoding="utf-8")
    except OSError as error:
        raise OSError(f"Impossible de lire '{path}' : {error}") from error

    tokens = Lexer(source).tokenize()
    program = Parser(tokens).parse()
    Interpreter(base_dir=path.parent).execute(program)


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="pyq",
        description="Exécute un programme écrit en PyQ.",
        epilog="Exemple : pyq start.pyq",
    )
    parser.add_argument("fichier", nargs="?", help="fichier source .pyq à exécuter")
    parser.add_argument("--version", action="version", version=f"PyQ {__version__}")
    args = parser.parse_args(argv)

    if not args.fichier:
        parser.print_help()
        return 2

    try:
        run_file(args.fichier)
    except SyntaxError as error:
        print(error, file=sys.stderr)
        return 1
    except PyQRuntimeError as error:
        line = getattr(error.node, "line", None)
        prefix = f"Erreur d'exécution à la ligne {line}" if line is not None else "Erreur d'exécution"
        print(f"{prefix} : {error.message}", file=sys.stderr)
        return 1
    except OSError as error:
        print(error, file=sys.stderr)
        return 1
    return 0
