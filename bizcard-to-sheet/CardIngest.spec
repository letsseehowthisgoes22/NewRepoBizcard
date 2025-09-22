# -*- mode: python ; coding: utf-8 -*-

import sys

sys.setrecursionlimit(10000)

block_cipher = None


a = Analysis(
    ['runner.py'],
    pathex=[],
    binaries=[],
    datas=[],
    hiddenimports=[
        'pillow_heif.HeifImagePlugin',
        'pillow_heif._libheif_cffi',
        'tkinter',
        'tkinter.ttk',
        'PIL.ImageTk',
        'PIL._tkinter_finder',
        'app',
        'app.main',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)
pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='CardIngest',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='CardIngest'
)

app = BUNDLE(
    coll,
    name='CardIngest.app',
    icon=None,
    bundle_identifier='com.cardingest.app'
)
