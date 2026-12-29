# PyInstaller build configuration for the standalone PyQ executable.
a = Analysis(
    ["pyq_launcher.py"],
    pathex=[],
    binaries=[],
    datas=[],
    hiddenimports=["pyq.interpreter", "pyq.lexer", "pyq.parser", "pyq.ast"],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)
exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name="pyq",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=True,
    disable_windowed_traceback=False,
)
