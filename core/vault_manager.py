"""
core/vault_manager.py — CRUD operations on the encrypted vault.
Passwords are stored encrypted; decrypted only on access.
"""
import uuid
from datetime import datetime
from core.encryptor import encrypt, decrypt
from utils.file_handler import read_json, write_json
from utils.constants import VAULT_FILE


# ── Internal helpers ──────────────────────────────────────────────────────────

def _load_raw() -> list:
    return read_json(VAULT_FILE, default=[])

def _save_raw(entries: list) -> bool:
    return write_json(VAULT_FILE, entries)

def _decrypt_entry(e: dict) -> dict:
    """Return a copy of entry with password decrypted."""
    copy = dict(e)
    copy['password_plain'] = decrypt(e.get('password', ''))
    return copy


# ── Public API ────────────────────────────────────────────────────────────────

def add_entry(site: str, username: str, password: str,
              category: str = 'General', notes: str = '', url: str = '') -> bool:
    entries = _load_raw()
    entries.append({
        'id':         str(uuid.uuid4()),
        'site':       site.strip(),
        'username':   username.strip(),
        'password':   encrypt(password),
        'category':   category,
        'notes':      notes.strip(),
        'url':        url.strip(),
        'created_at': datetime.now().isoformat(),
        'updated_at': datetime.now().isoformat(),
    })
    return _save_raw(entries)


def get_all(search: str = '', category: str = 'All') -> list:
    """Return decrypted entries filtered by search + category."""
    entries = [_decrypt_entry(e) for e in _load_raw()]
    if category and category != 'All':
        entries = [e for e in entries if e.get('category') == category]
    if search:
        q = search.lower()
        entries = [e for e in entries
                   if q in e.get('site', '').lower()
                   or q in e.get('username', '').lower()
                   or q in e.get('notes', '').lower()
                   or q in e.get('category', '').lower()]
    return entries


def get_by_id(entry_id: str) -> dict | None:
    for e in _load_raw():
        if e['id'] == entry_id:
            return _decrypt_entry(e)
    return None


def update_entry(entry_id: str, **kwargs) -> bool:
    entries = _load_raw()
    for e in entries:
        if e['id'] == entry_id:
            for k, v in kwargs.items():
                if k == 'password':
                    e['password'] = encrypt(v)
                else:
                    e[k] = v
            e['updated_at'] = datetime.now().isoformat()
            return _save_raw(entries)
    return False


def delete_entry(entry_id: str) -> bool:
    entries = _load_raw()
    new = [e for e in entries if e['id'] != entry_id]
    if len(new) == len(entries):
        return False
    return _save_raw(new)


def get_categories_used() -> list:
    cats = sorted({e.get('category', 'General') for e in _load_raw()})
    return cats


def count() -> int:
    return len(_load_raw())


def get_all_raw() -> list:
    """For export — returns raw (encrypted) entries."""
    return _load_raw()


def replace_all(entries: list) -> bool:
    """For import — replace entire vault with given raw entries."""
    return _save_raw(entries)
