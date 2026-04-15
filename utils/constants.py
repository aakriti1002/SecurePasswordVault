"""utils/constants.py — All app-wide constants."""
import os, sys

# ── Data directory ─────────────────────────────────────────────────────────────
# When running as a PyInstaller .exe, sys.frozen is True and the extraction
# temp dir (sys._MEIPASS) is wiped on exit — we MUST NOT store user data there.
# Instead, use %APPDATA%\SecurePasswordVault so the vault persists across runs.
# When running as a normal Python script, keep data/ next to main.py as before.
if getattr(sys, 'frozen', False):
    # Running inside a PyInstaller bundle
    DATA_DIR = os.path.join(os.environ.get('APPDATA', os.path.expanduser('~')),
                            'SecurePasswordVault', 'data')
else:
    # Running from source
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    DATA_DIR = os.path.join(BASE_DIR, 'data')

VAULT_FILE  = os.path.join(DATA_DIR, 'vault.json')
MASTER_FILE = os.path.join(DATA_DIR, 'master.json')
KEY_FILE    = os.path.join(DATA_DIR, 'key.key')

CATEGORIES  = ['All','General','Social','Banking','Work','Shopping','College','Email','Gaming','Other']

CATEGORY_META = {
    'General':  {'dot':'#718096','bg':'#EEF1F5','fg':'#2D3748'},
    'Social':   {'dot':'#38A169','bg':'#F0FFF4','fg':'#22543D'},
    'Banking':  {'dot':'#E65100','bg':'#FFFAF0','fg':'#7B341E'},
    'Work':     {'dot':'#6A1B9A','bg':'#FAF5FF','fg':'#44337A'},
    'Shopping': {'dot':'#AD1457','bg':'#FFF5F7','fg':'#702459'},
    'College':  {'dot':'#00695C','bg':'#E6FFFA','fg':'#234E52'},
    'Email':    {'dot':'#B7791F','bg':'#FFFFF0','fg':'#744210'},
    'Gaming':   {'dot':'#4527A0','bg':'#EBF4FF','fg':'#2A4365'},
    'Other':    {'dot':'#4A5568','bg':'#EDF2F7','fg':'#2D3748'},
}


# ══════════════════════════════════════════════════════════════════════════════
# SESSION SETTINGS  —  Change these numbers to control app behaviour
# ══════════════════════════════════════════════════════════════════════════════

# How many seconds of inactivity before the vault auto-locks
# Examples:  30 = 30 seconds  |  120 = 2 minutes  |  300 = 5 minutes
SESSION_TIMEOUT = 120

# How many wrong master-password attempts are allowed before lockout
MAX_LOGIN_ATTEMPTS = 3

# How many seconds the app stays locked after too many failed attempts
# Examples:  30 = 30 seconds  |  60 = 1 minute  |  120 = 2 minutes
LOCKOUT_SECONDS = 60

# How many seconds after copying a password before clipboard is auto-wiped
# Examples:  15 = 15 seconds  |  30 = 30 seconds  |  60 = 1 minute
CLIPBOARD_CLEAR_DELAY = 30

# Focus-loss lock delay — NOTE: locking on focus loss is now INSTANT (zero delay).
# The vault covers itself with an opaque lock screen the moment the OS reports
# the window has lost focus.  This constant is kept for reference only.
FOCUS_LOSS_LOCK_DELAY_MS = 0

# ══════════════════════════════════════════════════════════════════════════════

# ── Fonts ─────────────────────────────────────────────────────────────────────
FONT_TITLE   = ('Segoe UI', 20, 'bold')
FONT_H2      = ('Segoe UI', 14, 'bold')
FONT_H3      = ('Segoe UI', 11, 'bold')
FONT_BODY    = ('Segoe UI', 10)
FONT_BODY_B  = ('Segoe UI', 10, 'bold')
FONT_SMALL   = ('Segoe UI', 9)
FONT_TINY    = ('Segoe UI', 8)
FONT_MONO    = ('Consolas', 10)
FONT_SIDEBAR = ('Segoe UI', 10)
FONT_SIDEBAR_TITLE = ('Segoe UI', 12, 'bold')

# ── Light Theme ───────────────────────────────────────────────────────────────
LIGHT = {
    'bg':'#F5F7FA','bg2':'#FFFFFF','bg3':'#EEF1F5','bg4':'#E2E8F0',
    'sidebar':'#1E2A3A','sidebar2':'#2D3F55','sidebar_text':'#E8EDF5',
    'sidebar_muted':'#94A3B8','sidebar_hover':'#2D3F55','sidebar_sel':'#3B5BDB',
    'topbar':'#FFFFFF','text':'#1A1A2E','text2':'#4A5568','muted':'#718096',
    'border':'#E2E8F0','accent':'#3B5BDB','accent2':'#4ECDC4',
    'success':'#38A169','warning':'#DD6B20','danger':'#E53E3E',
    'card':'#FFFFFF','row_alt':'#FAFBFC','row_hover':'#EBF8FF','row_sel':'#EEF3FF',
    'input_bg':'#F7FAFC','input_border':'#CBD5E0',
    'strong':'#38A169','medium':'#DD6B20','weak':'#E53E3E',
    'btn_txt':'#FFFFFF','sep':'#E2E8F0',
    'tag_bg':'#EEF1F5','tag_fg':'#2D3748',
}

# ── Dark Theme ────────────────────────────────────────────────────────────────
DARK = {
    'bg':'#0D1117','bg2':'#161B22','bg3':'#21262D','bg4':'#30363D',
    'sidebar':'#010409','sidebar2':'#1C2128','sidebar_text':'#E6EDF3',
    'sidebar_muted':'#6E7681','sidebar_hover':'#1C2128','sidebar_sel':'#388BFD',
    'topbar':'#161B22','text':'#E6EDF3','text2':'#8B949E','muted':'#6E7681',
    'border':'#30363D','accent':'#388BFD','accent2':'#39D353',
    'success':'#3FB950','warning':'#D29922','danger':'#F85149',
    'card':'#161B22','row_alt':'#1C2128','row_hover':'#1F2937','row_sel':'#1E3A5F',
    'input_bg':'#0D1117','input_border':'#30363D',
    'strong':'#3FB950','medium':'#D29922','weak':'#F85149',
    'btn_txt':'#FFFFFF','sep':'#30363D',
    'tag_bg':'#21262D','tag_fg':'#8B949E',
}
