"""Distinct PyInstaller entry point; avoids colliding with the pyq package."""

from pyq.cli import main


if __name__ == "__main__":
    raise SystemExit(main())
