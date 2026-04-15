"""
core/auth.py — Master password: SHA-256 + PBKDF2, change password, lockout.
"""
import hashlib, secrets, time
from utils.file_handler import read_json, write_json
from utils.constants import MASTER_FILE, MAX_LOGIN_ATTEMPTS, LOCKOUT_SECONDS

# ── In-memory lockout state ───────────────────────────────────────────────────
_attempts = 0
_locked_until = 0.0


def is_master_set() -> bool:
    d = read_json(MASTER_FILE)
    return bool(d.get('key'))


def set_master_password(password: str) -> bool:
    salt = secrets.token_hex(32)
    key  = _derive(password, salt)
    return write_json(MASTER_FILE, {'salt': salt, 'key': key, 'iters': 260_000})


def verify_password(password: str) -> bool:
    global _attempts, _locked_until
    # Lockout check
    if time.time() < _locked_until:
        return False
    d = read_json(MASTER_FILE)
    if not d:
        return False
    result = secrets.compare_digest(_derive(password, d['salt'], d.get('iters', 260_000)), d['key'])
    if result:
        _attempts = 0
    else:
        _attempts += 1
        if _attempts >= MAX_LOGIN_ATTEMPTS:
            _locked_until = time.time() + LOCKOUT_SECONDS
            _attempts = 0
    return result


def change_password(old_pw: str, new_pw: str) -> tuple[bool, str]:
    if not verify_password(old_pw):
        return False, 'Current password is incorrect.'
    set_master_password(new_pw)
    return True, 'Password changed successfully.'


def lockout_remaining() -> int:
    rem = int(_locked_until - time.time())
    return max(0, rem)


def attempts_remaining() -> int:
    return max(0, MAX_LOGIN_ATTEMPTS - _attempts)


def _derive(password: str, salt: str, iters: int = 260_000) -> str:
    return hashlib.pbkdf2_hmac(
        'sha256', password.encode(), salt.encode(), iters
    ).hex()
