# SecurePasswordVault.spec
# PyInstaller build spec — generated for Secure Password Vault
# Run:  pyinstaller SecurePasswordVault.spec

block_cipher = None

a = Analysis(
    ['main.py'],
    pathex=['.'],
    binaries=[],
    datas=[],          # No static assets to bundle (data files go to AppData)
    hiddenimports=[
        'cryptography',
        'cryptography.fernet',
        'cryptography.hazmat.primitives',
        'cryptography.hazmat.primitives.kdf.pbkdf2',
        'cryptography.hazmat.backends',
        'cryptography.hazmat.backends.openssl',
        'tkinter',
        'tkinter.ttk',
        'tkinter.messagebox',
        'tkinter.filedialog',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        'matplotlib', 'numpy', 'pandas', 'PIL', 'PyQt5',
        'scipy', 'sklearn', 'tensorflow', 'torch',
        'unittest', 'test', 'email', 'html', 'http',
        'xmlrpc', 'xml', 'pydoc',
    ],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='SecurePasswordVault',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,                  # Compress the exe (install UPX for smaller size)
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,             # No black terminal window
    disable_windowed_traceback=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    # icon='assets/icon.ico',  # Uncomment if you add an icon file
)
