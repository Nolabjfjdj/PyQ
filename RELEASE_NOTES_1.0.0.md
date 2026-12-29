# PyQ 1.0.0

PyQ 1.0.0 stabilizes the French-language interpreted programming language, its command-line interface, and its Python package.

## Highlights

- PyQ has its own lexer, parser, AST, and interpreter. Programs are not transpiled to Python.
- The collection runtime supports list, dictionary, tuple, and set methods covered by the test suite.
- Imports load `.pyq` files, resolve nested relative paths from the importing file, and avoid re-executing cached modules.
- The CLI supports `pyq programme.pyq`, `pyq --help`, and `pyq --version`.
- The Windows installer puts the standalone `pyq.exe` on the user PATH. Python does not need to be installed separately for that executable.
- The Python package requires Python 3.10 or newer and exposes the `pyq` command.
- PyQ is not fully compatible with Python. Python modules cannot be imported from PyQ programs; see the language reference for supported syntax and built-ins.

## Installation

### Windows

Download `PyQ-Setup-1.0.0-windows-x64.exe` from this release and run it. Open a new terminal, then run:

```text
pyq --version
pyq start.pyq
```

### Python package

Install the wheel attached to the release:

```powershell
python -m pip install .\pyq_langue-1.0.0-py3-none-any.whl
pyq --version
```

Or install from a source checkout with Python 3.10 or newer:

```powershell
python -m pip install .
```

## Validation

The release candidate is checked by GitHub Actions on Python 3.10, 3.11, 3.12, and 3.13. The workflow runs unit, CLI, module, and example integration tests, then builds and installs the source and wheel distributions.
