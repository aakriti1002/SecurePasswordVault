"""ui/login_ui.py — Premium two-panel login redesign (fixed layout).
- Resizable window, starts maximised
- Left panel always 40% width via place() — scales with window
- Right panel always 60% width via place() — scales with window
- Light / Dark theme toggle (☀ / ☾ ) top-right corner
- Shield polygon drawn with explicit points (clean heraldic shape)
- All original login / setup logic preserved
"""
import tkinter as tk
import math, threading
import core
from utils.constants import *

# ── Left panel colours (purple gradient — same in both themes) ─────────────────
_L = {
    'bg_top':   '#3730a3',
    'bg_bot':   '#1e1b4b',
    'blob':     '#4338ca',
    'title':    '#ffffff',
    'accent':   '#a5b4fc',
    'tagline':  '#e0e7ff',
    'badge_bg': '#312e81',
    'badge_fg': '#c7d2fe',
    'badge_bd': '#4f46e5',
}

# ── Right panel — Dark theme ───────────────────────────────────────────────────
_DARK = {
    'bg':       '#0f0c29',
    'label':    '#a5b4fc',
    'title':    '#ffffff',
    'sub':      '#94a3b8',
    'input_bg': '#1e1b4b',
    'input_bd': '#4338ca',
    'input_fg': '#e0e7ff',
    'btn_bg':   '#1e1b4b',
    'btn_fg':   '#ffffff',
    'btn_hov':  '#312e81',
    'link':     '#818cf8',
    'danger':   '#f87171',
    'muted':    '#4b5563',
    'sep':      '#1e1b4b',
    'toggle':   '☀',          # icon shown when dark (click → go light)
}

# ── Right panel — Light theme ──────────────────────────────────────────────────
_LIGHT = {
    'bg':       '#f8f7ff',
    'label':    '#4f46e5',
    'title':    '#1e1b4b',
    'sub':      '#6b7280',
    'input_bg': '#ffffff',
    'input_bd': '#a5b4fc',
    'input_fg': '#1e1b4b',
    'btn_bg':   '#4f46e5',
    'btn_fg':   '#ffffff',
    'btn_hov':  '#4338ca',
    'link':     '#4f46e5',
    'danger':   '#dc2626',
    'muted':    '#9ca3af',
    'sep':      '#e5e7eb',
    'toggle':   '☾',          # icon shown when light (click → go dark)
}


class LoginUI(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title('Secure Password Vault')
        self._result_password = None
        self._pw_shown        = False
        self._dark_mode       = True
        self._T               = _DARK

        # Window — resizable, start in a good default; user can maximise
        self.geometry('960x580')
        self.minsize(720, 480)
        self.resizable(True, True)
        self._center(960, 580)
        self.configure(bg=self._T['bg'])

        self._build()

        # Redraw left panel whenever window is resized
        self.bind('<Configure>', self._on_resize)

    # ── helpers ───────────────────────────────────────────────────────────────
    def _center(self, w, h):
        self.update_idletasks()
        sw, sh = self.winfo_screenwidth(), self.winfo_screenheight()
        self.geometry(f'{w}x{h}+{(sw-w)//2}+{(sh-h)//2}')

    def _lerp(self, c1, c2, t):
        r1,g1,b1 = int(c1[1:3],16),int(c1[3:5],16),int(c1[5:7],16)
        r2,g2,b2 = int(c2[1:3],16),int(c2[3:5],16),int(c2[5:7],16)
        return f'#{int(r1+(r2-r1)*t):02x}{int(g1+(g2-g1)*t):02x}{int(b1+(b2-b1)*t):02x}'

    def _on_resize(self, event=None):
        if hasattr(self, '_left_cv'):
            self._draw_left(self._left_cv)

    # ── main build ────────────────────────────────────────────────────────────
    def _build(self):
        for w in self.winfo_children():
            w.destroy()
        T = self._T
        self.configure(bg=T['bg'])

        # Root container — fills entire window
        root = tk.Frame(self, bg=T['bg'])
        root.pack(fill='both', expand=True)

        # ── LEFT: canvas placed at [0, 0] → 40 % width ──────────────────────
        self._left_cv = tk.Canvas(root, bg=_L['bg_top'], highlightthickness=0)
        self._left_cv.place(relx=0, rely=0, relwidth=0.40, relheight=1.0)
        self._left_cv.bind('<Configure>', lambda e: self._draw_left(self._left_cv))

        # ── RIGHT: frame placed at [40%, 0] → 60 % width ────────────────────
        right = tk.Frame(root, bg=T['bg'])
        right.place(relx=0.40, rely=0, relwidth=0.60, relheight=1.0)
        self._build_right(right)

        # Draw left after widgets are laid out
        self.after(60, lambda: self._draw_left(self._left_cv))

    # ─────────────────────────────────────────────────────────────────────────
    # LEFT PANEL
    # ─────────────────────────────────────────────────────────────────────────
    def _draw_left(self, cv):
        cv.delete('all')
        W = cv.winfo_width()  or int(self.winfo_width() * 0.4)
        H = cv.winfo_height() or self.winfo_height()

        # Gradient background
        steps = 80
        for i in range(steps):
            t  = i / steps
            c  = self._lerp(_L['bg_top'], _L['bg_bot'], t)
            y0 = int(H * i / steps)
            y1 = int(H * (i+1) / steps) + 1
            cv.create_rectangle(0, y0, W, y1, fill=c, outline='')

        # Decorative blobs — positioned to NEVER cover the title text area
        # Top-left blob sits behind the lower half of the panel
        cv.create_oval(-W*0.25, H*0.38, W*0.65, H*0.92,
                       fill=self._lerp(_L['bg_top'], _L['blob'], 0.55), outline='')
        # Bottom-right blob
        cv.create_oval(W*0.45, H*0.65, W*1.35, H*1.35,
                       fill=self._lerp(_L['bg_bot'], _L['blob'], 0.45), outline='')
        # Mid-right accent
        cv.create_oval(W*0.6, H*0.42, W*1.15, H*0.78,
                       fill=self._lerp(_L['bg_bot'], _L['blob'], 0.3), outline='')

        # ── Vertical positions — fixed so nothing overlaps ─────────────────
        mid_x    = W // 2
        wt_y     = int(H * 0.10)   # "WELCOME TO"
        secure_y = int(H * 0.17)   # "SECURE"
        pass_y   = int(H * 0.24)   # "PASSWORD"
        vault_y  = int(H * 0.31)   # "VAULT"
        shield_y = int(H * 0.53)   # shield centre  (gap ≥ H*0.12 from VAULT)
        tag_y    = int(H * 0.74)   # tagline
        badge_y  = int(H * 0.86)   # badges

        # "WELCOME TO"
        cv.create_text(mid_x, wt_y,
                       text='WELCOME TO', fill=_L['accent'],
                       font=('Segoe UI', max(7, W//40), 'bold'), anchor='center')

        # "SECURE / PASSWORD / VAULT"
        fs = max(13, W//23)
        for y, word, col in [
            (secure_y, 'SECURE',   _L['title']),
            (pass_y,   'PASSWORD', _L['accent']),
            (vault_y,  'VAULT',    _L['title']),
        ]:
            cv.create_text(mid_x, y, text=word, fill=col,
                           font=('Segoe UI', fs, 'bold'), anchor='center')

        # Shield + lock (smaller radius so it never touches "VAULT")
        shield_r = int(min(W, H) * 0.13)
        self._draw_shield(cv, mid_x, shield_y, shield_r)

        # Tagline
        cv.create_text(mid_x, tag_y,
                       text='Your secrets, locked tight —\nencrypted, offline, always safe.',
                       fill=_L['tagline'], font=('Segoe UI', max(8, W//44)),
                       anchor='center', justify='center')

        # Pill badges
        badges = ['Encrypted', 'Offline', 'Zero cloud']
        bw = max(68, W // 4)
        bh = max(20, int(H * 0.042))
        gap = max(6, W // 52)
        total = len(badges) * bw + (len(badges)-1) * gap
        bx = (W - total) // 2
        for txt in badges:
            self._draw_pill(cv, bx, badge_y, bw, bh, txt)
            bx += bw + gap

    def _draw_shield(self, cv, cx, cy, r):
        """Draw a heraldic shield with a padlock using explicit polygon points."""
        # Glow rings behind shield
        for dr in [r+14, r+9, r+4]:
            shade = self._lerp(_L['blob'], _L['bg_bot'], 0.4)
            cv.create_oval(cx-dr, cy-dr-4, cx+dr, cy+dr+4, fill=shade, outline='')

        # Shield polygon — classic flat-top heraldic shield
        sw, sh = r, int(r * 1.4)
        pts = [
            cx - sw, cy - sh,          # top-left
            cx + sw, cy - sh,          # top-right
            cx + sw, cy + sh//3,       # right side
            cx,      cy + sh,          # bottom point
            cx - sw, cy + sh//3,       # left side
        ]
        cv.create_polygon(pts, fill='#2d2a7a', outline='#6366f1', width=2,
                          smooth=False)

        # Inner shield
        iw, ih = int(sw*0.75), int(sh*0.75)
        ipts = [
            cx - iw, cy - ih,
            cx + iw, cy - ih,
            cx + iw, cy + ih//3,
            cx,      cy + ih,
            cx - iw, cy + ih//3,
        ]
        cv.create_polygon(ipts, fill='#312e81', outline='#818cf8', width=1,
                          smooth=False)

        # Lock body
        lw, lh = int(r*0.55), int(r*0.50)
        lx, ly = cx - lw//2, cy - lh//4
        cv.create_rectangle(lx, ly, lx+lw, ly+lh,
                            fill='#6366f1', outline='#a5b4fc', width=2)

        # Lock shackle
        sa = int(r*0.25)
        cv.create_arc(cx-sa, ly-sa*2, cx+sa, ly,
                      start=0, extent=180,
                      style='arc', outline='#a5b4fc', width=max(2, r//18))

        # Keyhole
        ks = max(3, lw//6)
        cv.create_oval(cx-ks, ly+lh//4, cx+ks, ly+lh//4+ks*2,
                       fill='#312e81', outline='')
        cv.create_rectangle(cx-ks//2, ly+lh//4+ks*2-1,
                            cx+ks//2, ly+lh-3,
                            fill='#312e81', outline='')

    def _draw_pill(self, cv, x, y, w, h, text):
        r = h // 2
        # Fill
        cv.create_rectangle(x+r, y, x+w-r, y+h,
                            fill=_L['badge_bg'], outline='')
        cv.create_oval(x, y, x+h, y+h, fill=_L['badge_bg'], outline='')
        cv.create_oval(x+w-h, y, x+w, y+h, fill=_L['badge_bg'], outline='')
        # Border
        cv.create_rectangle(x+r, y, x+w-r, y+h,
                            fill='', outline=_L['badge_bd'])
        cv.create_arc(x, y, x+h, y+h, start=90, extent=180,
                      style='arc', outline=_L['badge_bd'])
        cv.create_arc(x+w-h, y, x+w, y+h, start=270, extent=180,
                      style='arc', outline=_L['badge_bd'])
        # Text
        cv.create_text(x+w//2, y+h//2, text=text,
                       font=('Segoe UI', max(7, h//3), 'bold'),
                       fill=_L['badge_fg'], anchor='center')

    # ─────────────────────────────────────────────────────────────────────────
    # RIGHT PANEL
    # ─────────────────────────────────────────────────────────────────────────
    def _build_right(self, parent):
        T = self._T

        # ── Theme toggle button — top-right corner ───────────────────────────
        toggle = tk.Label(parent, text=T['toggle'],
                          font=('Segoe UI', 16),
                          bg=T['bg'], fg=T['label'],
                          cursor='hand2')
        toggle.place(relx=0.92, rely=0.04, anchor='ne')
        toggle.bind('<Button-1>', lambda _: self._toggle_theme())
        # Hover effect
        toggle.bind('<Enter>',
                    lambda _: toggle.config(fg=T['link']))
        toggle.bind('<Leave>',
                    lambda _: toggle.config(fg=T['label']))

        # ── Vertically centred form card ─────────────────────────────────────
        card = tk.Frame(parent, bg=T['bg'], padx=52)
        card.place(relx=0.0, rely=0.5, anchor='w', relwidth=1.0)

        # Brand micro-label
        tk.Label(card, text='SECURE PASSWORD VAULT',
                 font=('Segoe UI', 8, 'bold'),
                 bg=T['bg'], fg=T['label']).pack(anchor='w', pady=(0, 8))

        if core.is_master_set():
            self._build_login_form(card)
        else:
            self._build_setup_form(card)

    # ── Login form ────────────────────────────────────────────────────────────
    def _build_login_form(self, card):
        T = self._T

        tk.Label(card, text='Welcome back',
                 font=('Segoe UI', 24, 'bold'),
                 bg=T['bg'], fg=T['title']).pack(anchor='w')
        tk.Label(card,
                 text='Enter your master password to unlock the vault.',
                 font=('Segoe UI', 10),
                 bg=T['bg'], fg=T['sub'],
                 wraplength=340, justify='left').pack(anchor='w', pady=(4, 22))

        # MASTER PASSWORD label
        tk.Label(card, text='MASTER PASSWORD',
                 font=('Segoe UI', 8, 'bold'),
                 bg=T['bg'], fg=T['label']).pack(anchor='w', pady=(0, 5))

        # Input row
        pf = tk.Frame(card, bg=T['input_bg'],
                      highlightbackground=T['input_bd'], highlightthickness=1)
        pf.pack(fill='x', ipady=2)
        self.pw_var = tk.StringVar()
        self.pw_entry = tk.Entry(
            pf, textvariable=self.pw_var, show='*',
            font=('Segoe UI', 13),
            bg=T['input_bg'], fg=T['input_fg'],
            insertbackground=T['input_fg'],
            relief='flat', bd=0)
        self.pw_entry.pack(side='left', fill='x', expand=True,
                           padx=(14, 0), ipady=11)
        self.pw_entry.focus_set()
        self.pw_entry.bind('<Return>', lambda _: self._do_login())
        self.pw_entry.bind('<FocusIn>',  lambda _: pf.config(
            highlightbackground='#818cf8', highlightthickness=2))
        self.pw_entry.bind('<FocusOut>', lambda _: pf.config(
            highlightbackground=T['input_bd'], highlightthickness=1))

        # Eye toggle
        self._eye_btn = tk.Label(pf, text='👁',
                                 font=('Segoe UI', 13),
                                 bg=T['input_bg'], fg=T['label'],
                                 cursor='hand2', padx=12)
        self._eye_btn.pack(side='right', pady=6)
        self._eye_btn.bind('<Button-1>', self._toggle_eye)

        # Error message
        self.msg_var = tk.StringVar()
        tk.Label(card, textvariable=self.msg_var,
                 font=('Segoe UI', 9),
                 bg=T['bg'], fg=T['danger'],
                 wraplength=340, justify='left').pack(anchor='w', pady=(6, 0))

        # Unlock button
        btn_text = 'UNLOCK VAULT'
        btn = tk.Button(card,
                        text=btn_text,
                        font=('Segoe UI', 12, 'bold'),
                        bg=T['btn_bg'], fg=T['btn_fg'],
                        relief='flat', bd=0, cursor='hand2',
                        activebackground=T['btn_hov'],
                        activeforeground='#ffffff',
                        command=self._do_login)
        btn.bind('<Enter>', lambda _: btn.config(bg=T['btn_hov']))
        btn.bind('<Leave>', lambda _: btn.config(bg=T['btn_bg']))
        btn.pack(fill='x', ipady=12, pady=(16, 0))

        # "Forgot master password?" link — no divider lines, no extra options
        fp = tk.Label(card, text='Forgot master password?',
                      font=('Segoe UI', 9), bg=T['bg'], fg=T['link'],
                      cursor='hand2')
        fp.pack(anchor='w', pady=(18, 0))
        fp.bind('<Button-1>', lambda _: self._forgot_password())
        fp.bind('<Enter>', lambda _: fp.config(font=('Segoe UI', 9, 'underline')))
        fp.bind('<Leave>', lambda _: fp.config(font=('Segoe UI', 9)))

    # ── Setup form ────────────────────────────────────────────────────────────
    def _build_setup_form(self, card):
        T = self._T

        tk.Label(card, text='First Time Setup',
                 font=('Segoe UI', 24, 'bold'),
                 bg=T['bg'], fg=T['title']).pack(anchor='w')
        tk.Label(card,
                 text='Create a master password to encrypt your vault.\n'
                      'Write it down — there is no recovery option.',
                 font=('Segoe UI', 10),
                 bg=T['bg'], fg=T['danger'],
                 wraplength=340, justify='left').pack(anchor='w', pady=(4, 20))

        def pw_field(label_text, var_attr, bind_strength=False):
            tk.Label(card, text=label_text, font=('Segoe UI', 8, 'bold'),
                     bg=T['bg'], fg=T['label']).pack(anchor='w', pady=(0, 5))
            ff = tk.Frame(card, bg=T['input_bg'],
                          highlightbackground=T['input_bd'],
                          highlightthickness=1)
            ff.pack(fill='x', ipady=2)
            var = tk.StringVar()
            setattr(self, var_attr, var)
            ent = tk.Entry(ff, textvariable=var, show='*',
                           font=('Segoe UI', 13),
                           bg=T['input_bg'], fg=T['input_fg'],
                           insertbackground=T['input_fg'],
                           relief='flat', bd=0)
            ent.pack(fill='x', padx=(14, 14), ipady=11)
            if bind_strength:
                var.trace_add('write', self._update_strength)
                ent.focus_set()
            return ent

        pw_field('NEW MASTER PASSWORD', 'new_var', bind_strength=True)

        # Strength
        self.str_lbl = tk.Label(card, text='Strength: —',
                                font=('Segoe UI', 8),
                                bg=T['bg'], fg=T['muted'])
        self.str_lbl.pack(anchor='w', pady=(5, 2))
        self.str_cv = tk.Canvas(card, height=5, bg=T['input_bg'],
                                highlightthickness=0)
        self.str_cv.pack(fill='x', pady=(0, 12))
        self._str_rect = self.str_cv.create_rectangle(0, 0, 0, 5,
                                                       fill='#6366f1', width=0)

        ce = pw_field('CONFIRM PASSWORD', 'conf_var')
        ce.bind('<Return>', lambda _: self._do_setup())

        self.msg_var = tk.StringVar()
        tk.Label(card, textvariable=self.msg_var, font=('Segoe UI', 9),
                 bg=T['bg'], fg=T['danger'],
                 wraplength=340).pack(anchor='w', pady=(6, 0))

        btn = tk.Button(card, text='🔐   CREATE VAULT',
                        font=('Segoe UI', 12, 'bold'),
                        bg=T['btn_bg'], fg=T['btn_fg'],
                        relief='flat', bd=0, cursor='hand2',
                        activebackground=T['btn_hov'],
                        command=self._do_setup)
        btn.bind('<Enter>', lambda _: btn.config(bg=T['btn_hov']))
        btn.bind('<Leave>', lambda _: btn.config(bg=T['btn_bg']))
        btn.pack(fill='x', ipady=10, pady=(14, 0))

    # ── Logic ─────────────────────────────────────────────────────────────────
    def _toggle_eye(self, _=None):
        self._pw_shown = not self._pw_shown
        self.pw_entry.config(show='' if self._pw_shown else '*')
        self._eye_btn.config(text='🙈' if self._pw_shown else '👁')

    def _toggle_theme(self):
        self._dark_mode = not self._dark_mode
        self._T = _DARK if self._dark_mode else _LIGHT
        self._build()

    def _forgot_password(self):
        """Show a themed dialog explaining that there is no password recovery,
        and offer to reset the vault (wipe all data and start fresh)."""
        T = self._T
        dlg = tk.Toplevel(self)
        dlg.title('Forgot Master Password')
        dlg.configure(bg=T['bg'])
        dlg.resizable(False, False)
        dlg.grab_set()

        W, H = 400, 260
        self.update_idletasks()
        px = self.winfo_rootx() + self.winfo_width()  // 2
        py = self.winfo_rooty() + self.winfo_height() // 2
        dlg.geometry(f'{W}x{H}+{px - W//2}+{max(20, py - H//2)}')

        # Header
        tk.Label(dlg, text='⚠  No Password Recovery',
                 font=('Segoe UI', 13, 'bold'),
                 bg=T['bg'], fg='#f87171').pack(anchor='w', padx=28, pady=(24, 8))

        tk.Label(dlg,
                 text='This vault uses strong encryption tied to your master '
                      'password. There is no recovery mechanism — not even we '
                      'can recover it.\n\n'
                      'Your only option is to reset the vault, which will '
                      'permanently delete all saved passwords.',
                 font=('Segoe UI', 9),
                 bg=T['bg'], fg=T['sub'],
                 wraplength=344, justify='left').pack(anchor='w', padx=28)

        # Buttons
        bf = tk.Frame(dlg, bg=T['bg'])
        bf.pack(fill='x', padx=28, pady=(20, 0))

        def reset_vault():
            import os
            from utils.constants import VAULT_FILE, MASTER_FILE, KEY_FILE
            import tkinter.messagebox as _mb
            confirm = _mb.askyesno(
                'Confirm Reset',
                'This will DELETE all your passwords and the master password.\n'
                'This action CANNOT be undone.\n\nAre you absolutely sure?',
                icon='warning', parent=dlg)
            if confirm:
                for f in [VAULT_FILE, MASTER_FILE, KEY_FILE]:
                    try:
                        os.remove(f)
                    except FileNotFoundError:
                        pass
                dlg.destroy()
                self._build()   # re-render login (will show setup form)

        tk.Button(bf, text='Cancel',
                  font=('Segoe UI', 10), bg=T['input_bg'], fg=T['label'],
                  relief='flat', bd=0, cursor='hand2', padx=16, pady=8,
                  command=dlg.destroy).pack(side='right', padx=(8, 0))
        tk.Button(bf, text='Reset Vault',
                  font=('Segoe UI', 10, 'bold'), bg='#7f1d1d', fg='#fca5a5',
                  relief='flat', bd=0, cursor='hand2', padx=16, pady=8,
                  command=reset_vault).pack(side='right')

    def _do_login(self):
        rem = core.lockout_remaining()
        if rem > 0:
            self.msg_var.set(f'Too many attempts — locked for {rem}s.')
            return
        pw = self.pw_var.get().strip()
        if not pw:
            self.msg_var.set('Please enter your master password.')
            return
        if core.verify_password(pw):
            self._result_password = pw
            self.destroy()
        else:
            att  = core.attempts_remaining()
            rem2 = core.lockout_remaining()
            if rem2 > 0:
                self.msg_var.set(f'🔒 Locked. Wait {rem2}s.')
                self._countdown()
            else:
                self.msg_var.set(
                    f'Wrong password — {att} attempt{"s" if att!=1 else ""} left.')
            self.pw_var.set('')

    def _countdown(self):
        def tick():
            try:
                r = core.lockout_remaining()
                if r > 0:
                    self.after(0, lambda: self.msg_var.set(
                        f'🔒 Locked. Wait {r}s.'))
                    threading.Timer(1, tick).start()
                else:
                    self.after(0, lambda: self.msg_var.set(''))
            except Exception:
                pass
        threading.Timer(1, tick).start()

    def _do_setup(self):
        pw = self.new_var.get()
        cf = self.conf_var.get()
        r  = core.check_strength(pw)
        if r['score'] < 30:
            tip = r['tips'][0] if r.get('tips') else 'Make it longer.'
            self.msg_var.set('Too weak. ' + tip)
            return
        if pw != cf:
            self.msg_var.set('Passwords do not match.')
            return
        core.set_master_password(pw)
        self._result_password = pw
        self.destroy()

    def _update_strength(self, *_):
        pw  = self.new_var.get()
        if not pw:
            self.str_lbl.config(text='Strength: —', fg=self._T['muted'])
            self.str_cv.coords(self._str_rect, 0, 0, 0, 5)
            return
        r   = core.check_strength(pw)
        col = {'strong': '#4ade80', 'medium': '#fb923c',
               'weak': '#f87171'}.get(r['color_key'], '#6366f1')
        self.str_lbl.config(
            text=f"Strength: {r['label']}  ({r['score']}/100)", fg=col)
        self.str_cv.update_idletasks()
        w = int((self.str_cv.winfo_width() or 340) * r['bar_pct'])
        self.str_cv.coords(self._str_rect, 0, 0, w, 5)
        self.str_cv.itemconfig(self._str_rect, fill=col)
