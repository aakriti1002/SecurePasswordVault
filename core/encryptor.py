"""
core/encryptor.py — Fernet (AES-128-CBC + HMAC) encryption.
Key is stored in data/key.key (generated once, never changes).
"""
import os
from cryptography.fernet import Fernet, InvalidToken
from utils.constants import KEY_FILE
from utils.file_handler import ensure_data_dir


def _load_or_create_key() -> bytes:
    ensure_data_dir()
    if os.path.exists(KEY_FILE):
        with open(KEY_FILE, 'rb') as f:
            return f.read()
    key = Fernet.generate_key()
    with open(KEY_FILE, 'wb') as f:
        f.write(key)
    return key


def get_fernet() -> Fernet:
    return Fernet(_load_or_create_key())


def encrypt(plaintext: str) -> str:
    return get_fernet().encrypt(plaintext.encode()).decode()


def decrypt(token: str) -> str:
    try:
        return get_fernet().decrypt(token.encode()).decode()
    except (InvalidToken, Exception):
        return ''


def export_key() -> bytes:
    """Return raw key bytes for export."""
    return _load_or_create_key()


def import_key(key_bytes: bytes) -> bool:
    """Replace the encryption key (used during vault import)."""
    try:
        Fernet(key_bytes)   # validate
        ensure_data_dir()
        with open(KEY_FILE, 'wb') as f:
            f.write(key_bytes)
        return True
    except Exception:
        return False
