# 🔐 Secure Password Vault

### MITS Gwalior — Dept. of IT — Session 2025-26
**Student:** Aakriti Ahirwar (BTIT24O1002)

---

## ⬇️ Download & Run (Windows standalone)

> [!TIP]
> **No Python required.** Just download and run.

1. **[Download SecurePasswordVault.exe](https://github.com/aakriti1002/SecurePasswordVault/releases/latest/download/SecurePasswordVault.exe)**
2. Double-click the file to launch.
3. *Note: If Windows SmartScreen appears, click "More info" → "Run anyway".*

---

## ✨ Features

- 🛡️ **Premium UI**: Modern two-panel design with Dark/Light mode toggle.
- 🔑 **Strong Encryption**: AES-128 (Fernet) encryption for all your passwords.
- 🧱 **Brute-force Protection**: Auto-lock for 60s after 3 failed attempts.
- ⏳ **Session Auto-lock**: Automatically locks the vault after 2 minutes of inactivity.
- 📋 **Clipboard Hygiene**: Automatically clears copied passwords after 30 seconds.
- 📊 **Security Report**: Analyzes your vault for weak or reused passwords.
- 📤 **Export/Import**: Secure .spv backups with optional password protection.

---

## 🛠️ Developmental Setup (Run from source)

If you have Python installed and want to run the code directly:

1. **Clone the repo:**
   ```bash
   git clone https://github.com/aakriti1002/SecurePasswordVault.git
   ```
2. **Install dependencies:**
   ```bash
   pip install cryptography
   ```
3. **Run the app:**
   ```bash
   python main.py
   ```

---

## 📂 Project Structure

- `main.py`: Entry point for the application.
- `ui/`: Contains the Login and Main Dashboard interface.
- `core/`: Encryption, authentication, and vault management logic.
- `utils/`: Constants, themes, and file handling.
- `data/`: (Auto-generated) Stores your encrypted vault.

---

## 🛡️ Security Model
Vault data is encrypted locally using **PBKDF2-HMAC-SHA256** for key derivation with 260,000 iterations. Your master password is never stored; only its salted hash is kept for verification.

---

Developed with ❤️ by Aakriti Ahirwar.
