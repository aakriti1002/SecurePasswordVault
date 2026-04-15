"""
main.py — Entry point for Secure Password Vault.
Run: python main.py
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from ui.login_ui import LoginUI
from ui.app_ui   import AppUI


def main():
    # Show login / setup
    login = LoginUI()
    login.mainloop()

    # If login succeeded, launch main app
    if login._result_password:
        app = AppUI(login._result_password)
        app.mainloop()


if __name__ == '__main__':
    main()
