# -*- mode: python ; coding: utf-8 -*-
"""PyInstaller build for the RecapUpgrade desktop app.

Build modes (choose one via the RECAP_ONEFILE environment variable):

  onedir (default):
      py -3.12 -m PyInstaller --noconfirm --clean RecapUpgrade.spec
      -> dist\RecapUpgrade\RecapUpgrade.exe  (+ runtime folders next to it)

  onefile (single portable .exe, easiest to ship):
      set RECAP_ONEFILE=1
      py -3.12 -m PyInstaller --noconfirm --clean RecapUpgrade.spec
      -> dist\RecapUpgrade.exe  (everything bundled inside)

  powershell -ExecutionPolicy Bypass -File .\build_exe.ps1
      builds onedir by default; pass -OneFile to build the single .exe.

The spec bundles Python packages only. Large runtime files (ffmpeg,
recap_runtime, services, factory presets, .env.example) are bundled into the
single exe when RECAP_ONEFILE=1; for onedir they are copied next to the exe by
build_exe.ps1 so they can be replaced without rebuilding.
"""
import os
from pathlib import Path

from PyInstaller.utils.hooks import collect_all, collect_data_files, collect_submodules

ROOT = Path(SPECPATH).resolve()
ONEFILE = os.environ.get("RECAP_ONEFILE", "0") == "1"

datas = []
binaries = []
hiddenimports = [
    # Workers are launched by name from the packaged exe (--run-worker).
    "planner_worker",
    "render_worker",
    # Namespace package / dynamic imports.
    "services.text_overlay_service",
    "app_paths",
    # License modules are conditionally imported at startup.
    "license_core",
    "license_dialog",
]

# Packages with native DLLs, data files, or dynamic imports that PyInstaller's
# static analysis cannot see on its own.
COLLECT_ALL = [
    "faster_whisper",
    "ctranslate2",
    "av",
    "tokenizers",
    "onnxruntime",
    "edge_tts",
    "playwright",
    "tkinterdnd2",
    "huggingface_hub",
    "fontTools",
]
for package in COLLECT_ALL:
    package_datas, package_binaries, package_hiddenimports = collect_all(package)
    datas += package_datas
    binaries += package_binaries
    hiddenimports += package_hiddenimports

# google-genai ships a namespace package; collect it explicitly.
datas += collect_data_files("google.genai")
hiddenimports += collect_submodules("google.genai")
hiddenimports += collect_submodules("pydantic")

# Program data files bundled into the single-file exe.  For onedir these are
# copied next to the exe by build_exe.ps1 instead (so they stay replaceable).
if ONEFILE:
    datas += [
        (str(ROOT / "ffmpeg"), "ffmpeg"),
        (str(ROOT / "recap_runtime"), "recap_runtime"),
        (str(ROOT / "services"), "services"),
        (str(ROOT / "factory_presets.json"), "factory_presets.json"),
        (str(ROOT / ".env.example"), ".env.example"),
    ]

a = Analysis(
    [str(ROOT / "app" / "recap_upgrade.py")],
    pathex=[str(ROOT / "app"), str(ROOT)],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        # Optional MMS stack: not bundled (users can install it separately).
        "torch", "transformers", "scipy",
        # Unrelated heavy packages.
        "matplotlib", "pandas", "IPython", "pytest", "PyQt5", "PySide6",
    ],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries if ONEFILE else [],
    a.datas if ONEFILE else [],
    exclude_binaries=not ONEFILE,
    name="RecapUpgrade",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,          # GUI app - no console window. Workers are separate subprocesses.
    icon=str(ROOT / "assets" / "RecapUpgrade.ico"),
    version=str(ROOT / "assets" / "version_info.txt"),
)

# onedir: keep binaries/datas as separate files next to the exe.
if not ONEFILE:
    coll = COLLECT(
        exe,
        a.binaries,
        a.datas,
        strip=False,
        upx=False,
        name="RecapUpgrade",
    )
