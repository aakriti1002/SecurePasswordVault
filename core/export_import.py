"""
core/export_import.py — Export vault to file + import from file.
Export format: JSON containing the raw (already Fernet-encrypted) entries
plus the Fernet key itself, so the vault is portable across devices.
Optional: wrap the whole export in a second layer of password-based encryption.
"""
import json, base64, hashlib, secrets, os
from core.vault_manager import get_all_raw, replace_all
from core.encryptor     import export_key, import_key
from utils.file_handler import ensure_data_dir

try:
    from cryptography.fernet import Fernet
    _HAS_CRYPTO = True
except ImportError:
    _HAS_CRYPTO = False


def _pw_fernet(password: str, salt: bytes) -> 'Fernet':
    key = hashlib.pbkdf2_hmac('sha256', password.encode(), salt, 260_000, dklen=32)
    return Fernet(base64.urlsafe_b64encode(key))


def export_vault(dest_path: str, export_password: str = '') -> tuple[bool, str]:
    """
    Export vault to dest_path.
    If export_password given, wraps everything in an extra encryption layer.
    Returns (success, message).
    """
    try:
        payload = json.dumps({
            'entries': get_all_raw(),
            'key':     export_key().decode(),
        }).encode()

        if export_password and _HAS_CRYPTO:
            salt      = secrets.token_bytes(16)
            fernet    = _pw_fernet(export_password, salt)
            encrypted = fernet.encrypt(payload)
            data = {'protected': True,
                    'salt': base64.b64encode(salt).decode(),
                    'data': base64.b64encode(encrypted).decode()}
        else:
            data = {'protected': False,
                    'data': base64.b64encode(payload).decode()}

        with open(dest_path, 'w') as f:
            json.dump(data, f, indent=2)
        return True, f'Vault exported successfully to:\n{dest_path}'
    except Exception as ex:
        return False, f'Export failed: {ex}'


def import_vault(src_path: str, import_password: str = '',
                 merge: bool = False) -> tuple[bool, str]:
    """
    Import vault from src_path.
    merge=True  → add imported entries alongside existing ones.
    merge=False → replace entire vault.
    Returns (success, message).
    """
    try:
        with open(src_path, 'r') as f:
            data = json.load(f)

        raw = base64.b64decode(data['data'])

        if data.get('protected'):
            if not import_password:
                return False, 'This export is password-protected. Please enter the export password.'
            salt    = base64.b64decode(data['salt'])
            fernet  = _pw_fernet(import_password, salt)
            raw     = fernet.decrypt(raw)

        payload  = json.loads(raw)
        entries  = payload['entries']
        key_str  = payload.get('key', '')

        if key_str:
            import_key(key_str.encode())

        if merge:
            existing = get_all_raw()
            existing_ids = {e['id'] for e in existing}
            new_entries  = [e for e in entries if e['id'] not in existing_ids]
            replace_all(existing + new_entries)
            msg = f'Merged {len(new_entries)} new entries into vault.'
        else:
            replace_all(entries)
            msg = f'Vault replaced with {len(entries)} imported entries.'

        return True, msg
    except Exception as ex:
        return False, f'Import failed: {ex}'
