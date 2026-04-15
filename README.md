# 🔐 Secure Password Vault

### MITS Gwalior — Dept. of IT — Session Jan–May 2025

**Student:** Aakriti Ahirwar (BTIT24O1002) | **Supervisors:** Rajeev Kumar & Tanuja

---

## Quick Start (from source)

```bash
pip install cryptography
python main.py
```

---

## ⬇️ Download & Run (no Python needed)

> Just double-click — no installation required.

1. Go to [**Releases**](https://github.com/aakriti1002/secure-password-vault/releases/latest)
2. Download `SecurePasswordVault.exe`
3. Double-click to launch

**Your data** is stored in `%APPDATA%\SecurePasswordVault\data\` — never leaves your machine.

> ⚠️ Windows may show a SmartScreen warning. Click **More info → Run anyway** — the app is open source and safe.

---

## Project Structure

```
secure_password_vault/
├── main.py                    ← Entry point — run this
│
├── core/
│   ├── auth.py                ← PBKDF2 master password hashing + lockout
│   ├── encryptor.py           ← Fernet AES encryption/decryption
│   ├── vault_manager.py       ← CRUD operations (add/view/edit/delete/search)
│   ├── export_import.py       ← Export & import vault (with optional password)
│   └── strength.py            ← Password strength + vault strength report
│
├── ui/
│   ├── login_ui.py            ← Login + first-time setup screen
│   ├── app_ui.py              ← Main dashboard (sidebar + table + details)
│   └── dialogs.py             ← All popup dialogs
│
├── utils/
│   ├── constants.py           ← Themes, fonts, paths, categories
│   └── file_handler.py        ← Safe JSON read/write
│
├── data/                      ← Auto-created on first run
│   ├── vault.json             ← Fernet-encrypted password entries
│   ├── master.json            ← PBKDF2 hash of master password
│   └── key.key                ← Fernet encryption key
│
└── requirements.txt
```

---

## Features

| Feature                | Details                                                       |
| ---------------------- | ------------------------------------------------------------- |
| Master password        | PBKDF2-HMAC-SHA256, 260k iterations, random salt              |
| Brute-force protection | Locks for 60s after 3 failed attempts                         |
| AES encryption         | Fernet (AES-128-CBC + HMAC-SHA256)                            |
| Full CRUD              | Add, view, edit, delete, search, categorise                   |
| Password strength      | Real-time score 0–100 with tips + badges                      |
| Password generator     | Cryptographically secure, configurable rules                  |
| Vault strength report  | Weak / reused / old password detection + grade                |
| Session auto-lock      | 5-minute inactivity timeout                                   |
| Clipboard auto-clear   | Auto-wipes clipboard after 30 seconds                         |
| Export / Import        | Encrypted .spv backup files, optional password, merge/replace |
| Clickable URLs         | Double-click row to open site in browser                      |
| Change master password | Re-authenticate before changing                               |
| Dark / light theme     | Toggle from sidebar                                           |
| Collapsible sidebar    | Hamburger menu                                                |

---

## Security Model

| Layer                    | Method                                           |
| ------------------------ | ------------------------------------------------ |
| Storage                  | Fernet AES-128-CBC + HMAC (cryptography library) |
| Key derivation           | PBKDF2-HMAC-SHA256, 260,000 iterations           |
| Timing attack protection | `secrets.compare_digest()`                       |
| Brute-force protection   | 60s lockout after 3 wrong attempts               |
| In-memory only           | Vault key never written to disk in plaintext     |
| Clipboard hygiene        | Auto-wipe after 30s                              |
| Session security         | Auto-lock after 5 min inactivity                 |
