"""
ui/app_ui.py — Main dashboard.
- Fully resizable layout using PanedWindow (drag dividers)
- Session timeout resets on ANY activity: mouse move, keypress, focus change
- Lock on window minimize / focus loss to another app
- All features wired up
"""
import tkinter as tk
from tkinter import ttk, messagebox
import webbrowser, time

import core
from utils.constants import *
from ui.dialogs import (EntryDialog, confirm_delete, GeneratorDialog,
                        ChangePasswordDialog, ExportImportDialog, HealthDialog)


class AppUI(tk.Tk):
    def __init__(self, master_password: str, theme: dict = None):
        super().__init__()
        self.master_password  = master_password
        self._theme           = theme or LIGHT
        self._active_category = 'All'
        self._selected_id     = None
        self._clipboard_timer      = None   # after() id for clipboard countdown
        self._clipboard_remaining  = 0       # seconds left in clipboard countdown
        self._session_locked       = False
        self._lock_overlay         = None
        self._inactivity_job       = None   # after() job ID for session lock
        self._autolock_remaining   = SESSION_TIMEOUT  # seconds shown in topbar countdown
        self._autolock_tick_job    = None   # after() id for per-second display tick

        self.title('Secure Password Vault')
        self.geometry('1240x720')
        self.minsize(860, 520)
        self._center()
        self.configure(bg=self._theme['bg'])
        self.protocol('WM_DELETE_WINDOW', self._on_close)

        # Bind activity events to reset the inactivity timer
        # FocusIn reset ensures the countdown starts fresh when user returns
        for event in ['<Any-KeyPress>', '<Any-ButtonPress>', '<Motion>', '<MouseWheel>', '<FocusIn>']:
            self.bind_all(event, lambda e: self._reset_inactivity_timer())

        # Bind FocusOut on the root window specifically for OS-level focus loss
        self.bind('<FocusOut>', self._on_focus_out)

        self._build_ui()
        self._setup_styles()
        self._refresh()
        self._reset_inactivity_timer()   # Start the initial watchdog timer

    def _center(self):
        self.update_idletasks()
        w, h = 1240, 720
        sw, sh = self.winfo_screenwidth(), self.winfo_screenheight()
        self.geometry(f'{w}x{h}+{(sw-w)//2}+{(sh-h)//2}')

    def T(self, k): return self._theme[k]

    # ─────────────────────────────────────────────────────────────────────────
    # UI BUILD
    # ─────────────────────────────────────────────────────────────────────────
    def _build_ui(self):
        T = self._theme
        self.configure(bg=T['bg'])

        # Top bar (fixed)
        self._topbar = tk.Frame(self, bg=T['topbar'], height=50,
                                highlightbackground=T['border'], highlightthickness=1)
        self._topbar.pack(fill='x', side='top')
        self._topbar.pack_propagate(False)
        self._build_topbar()

        # Status bar (fixed bottom)
        self._statusbar = tk.Frame(self, bg=T['bg3'], height=24,
                                   highlightbackground=T['border'], highlightthickness=1)
        self._statusbar.pack(fill='x', side='bottom')
        self._statusbar.pack_propagate(False)
        self._build_statusbar()

        # Body frame holds sidebar + resizable panes
        self._body = tk.Frame(self, bg=T['bg'])
        self._body.pack(fill='both', expand=True)

        # Sidebar packed directly so pack_forget/pack can toggle it cleanly
        self._sidebar_frame = tk.Frame(self._body, bg=T['sidebar'], width=220)
        self._sidebar_frame.pack(side='left', fill='y')
        self._sidebar_frame.pack_propagate(False)
        self._sidebar_visible = True
        self._build_sidebar()

        # Resizable PanedWindow for center + detail only
        self._paned = tk.PanedWindow(self._body, orient='horizontal',
                                     sashwidth=6, sashrelief='flat',
                                     bg=T['border'], bd=0)
        self._paned.pack(fill='both', expand=True)

        # Center pane
        self._center_frame = tk.Frame(self._paned, bg=T['bg'])
        self._paned.add(self._center_frame, minsize=380)
        self._build_content(self._center_frame)

        # Detail pane
        self._detail_frame = tk.Frame(self._paned, bg=T['bg2'], width=260)
        self._paned.add(self._detail_frame, minsize=180, width=260)
        self._build_detail_panel()

    # ── Top bar ───────────────────────────────────────────────────────────────
    def _build_topbar(self):
        T = self._theme
        tb = self._topbar
        # Hamburger
        tk.Button(tb, text='=', font=('Segoe UI',15,'bold'), bg=T['topbar'], fg=T['text2'],
                  relief='flat', bd=0, cursor='hand2', padx=14,
                  command=self._toggle_sidebar).pack(side='left', pady=8)
        tk.Label(tb, text='Secure Password Vault', font=FONT_H2,
                 bg=T['topbar'], fg=T['text']).pack(side='left', padx=2)

        right = tk.Frame(tb, bg=T['topbar']); right.pack(side='right', padx=12)
        # Session auto-lock status label
        self.timer_label = tk.Label(right, text='2:00', font=FONT_TINY,
                                    bg=T['topbar'], fg=T['muted'])
        self.timer_label.pack(side='right', padx=4)
        tk.Label(right, text='Auto-lock:', font=FONT_TINY,
                 bg=T['topbar'], fg=T['muted']).pack(side='right')

        # Clipboard countdown (hidden until a password is copied)
        self._clip_sep = tk.Label(right, text='|', font=FONT_TINY,
                                   bg=T['topbar'], fg=T['muted'])
        self._clip_sep.pack(side='right', padx=4)
        self._clip_lbl = tk.Label(right, text='', font=FONT_TINY,
                                   bg=T['topbar'], fg=T['warning'])
        self._clip_lbl.pack(side='right', padx=(0, 2))
        # Start both hidden
        self._clip_lbl.pack_forget()
        self._clip_sep.pack_forget()

        self._top_btn(right, 'Lock Now', self._lock_session, T['warning'])
        self._top_btn(right, '+ Add Password', self._open_add, T['accent'])

    def _top_btn(self, parent, text, cmd, bg):
        T = self._theme
        b = tk.Button(parent, text=text, command=cmd, bg=bg, fg='#fff',
                      font=FONT_SMALL, relief='flat', cursor='hand2', bd=0,
                      padx=12, pady=6,
                      activebackground=T['accent2'], activeforeground='#fff')
        b.pack(side='right', padx=4, pady=10)
        return b

    # ── Status bar ────────────────────────────────────────────────────────────
    def _build_statusbar(self):
        T = self._theme
        sb = self._statusbar
        self.status_var = tk.StringVar(value='Ready')
        tk.Label(sb, textvariable=self.status_var, font=FONT_TINY,
                 bg=T['bg3'], fg=T['muted']).pack(side='left', padx=10)
        tk.Label(sb, text='Drag dividers to resize panels  |  Double-click row to open URL  |  Delete key to delete selected',
                 font=FONT_TINY, bg=T['bg3'], fg=T['muted']).pack(side='right', padx=10)

    # ── Sidebar ───────────────────────────────────────────────────────────────
    def _build_sidebar(self):
        T = self._theme
        sb = self._sidebar_frame
        for w in sb.winfo_children(): w.destroy()

        hdr = tk.Frame(sb, bg=T['sidebar'], pady=14); hdr.pack(fill='x')
        tk.Label(hdr, text='Password Vault', font=FONT_SIDEBAR_TITLE,
                 bg=T['sidebar'], fg=T['sidebar_text']).pack(anchor='w', padx=16)
        tk.Label(hdr, text='Safe  |  Offline  |  Encrypted',
                 font=FONT_TINY, bg=T['sidebar'], fg=T['sidebar_muted']).pack(anchor='w', padx=16)
        tk.Frame(sb, bg=T['border'], height=1).pack(fill='x')

        # Count pill
        pill = tk.Frame(sb, bg=T['sidebar2'], pady=8); pill.pack(fill='x', padx=10, pady=10)
        tk.Label(pill, text=str(core.count()), font=('Segoe UI',20,'bold'),
                 bg=T['sidebar2'], fg=T['sidebar_text']).pack(side='left', padx=12)
        tk.Label(pill, text='passwords\nstored', font=FONT_TINY,
                 bg=T['sidebar2'], fg=T['sidebar_muted'], justify='left').pack(side='left')

        # Categories
        tk.Label(sb, text='CATEGORIES', font=('Segoe UI',8,'bold'),
                 bg=T['sidebar'], fg=T['sidebar_muted']).pack(anchor='w', padx=16, pady=(4,3))
        cats = ['All'] + core.get_categories_used()
        for cat in cats:
            active = cat == self._active_category
            prefix = '> ' if active else '   '
            b = tk.Button(sb, text=f'{prefix}{cat}', font=FONT_SIDEBAR, anchor='w',
                          bg=T['sidebar_sel'] if active else T['sidebar'],
                          fg=T['sidebar_text'],
                          relief='flat', cursor='hand2', bd=0, pady=6,
                          activebackground=T['sidebar_sel'], activeforeground=T['sidebar_text'],
                          command=lambda c=cat: self._set_category(c))
            b.pack(fill='x', padx=8, pady=1)

        tk.Frame(sb, bg=T['border'], height=1).pack(fill='x', padx=10, pady=8)

        # Action links
        for text, cmd in [
            ('Strength Report',    self._open_health),
            ('Generator',        self._open_generator),
            ('Export Vault',     self._open_export),
            ('Import Vault',     self._open_import),
            ('Change Password',  self._open_change_pw),
            ('Toggle Theme',     self._toggle_theme),
        ]:
            b = tk.Button(sb, text=text, command=cmd, font=FONT_SIDEBAR,
                          bg=T['sidebar'], fg=T['sidebar_muted'], anchor='w',
                          relief='flat', cursor='hand2', bd=0, pady=6,
                          activebackground=T['sidebar_hover'], activeforeground=T['sidebar_text'])
            b.pack(fill='x', padx=8, pady=1)
            b.bind('<Enter>', lambda e, btn=b: btn.config(bg=T['sidebar_hover'], fg=T['sidebar_text']))
            b.bind('<Leave>', lambda e, btn=b: btn.config(bg=T['sidebar'], fg=T['sidebar_muted']))

        tk.Frame(sb, bg=T['border'], height=1).pack(fill='x', padx=10, pady=8)
        tk.Button(sb, text='Logout', command=self._logout,
                  bg='#7B0000', fg='#FFAAAA', font=FONT_BODY_B,
                  relief='flat', cursor='hand2', bd=0, pady=9).pack(fill='x', padx=8, pady=(0,12))

    # ── Content area ─────────────────────────────────────────────────────────
    def _build_content(self, parent):
        T = self._theme
        # Search bar
        bar = tk.Frame(parent, bg=T['bg'], pady=9, padx=12); bar.pack(fill='x')
        sf = tk.Frame(bar, bg=T['input_bg'], highlightbackground=T['input_border'], highlightthickness=1)
        sf.pack(side='left', fill='x', expand=True)
        tk.Label(sf, text='Search:', font=FONT_SMALL, bg=T['input_bg'], fg=T['muted']).pack(side='left', padx=(8,0))
        self.search_var = tk.StringVar()
        self.search_var.trace_add('write', lambda *_: self._refresh())
        tk.Entry(sf, textvariable=self.search_var, font=FONT_BODY,
                 bg=T['input_bg'], fg=T['text'], insertbackground=T['text'],
                 relief='flat', bd=0).pack(side='left', fill='x', expand=True, ipady=8, padx=(4,8))
        tk.Label(bar, text='Category:', font=FONT_SMALL, bg=T['bg'], fg=T['muted']).pack(side='left', padx=(10,4))
        self.filter_cat = tk.StringVar(value='All')
        cb = ttk.Combobox(bar, textvariable=self.filter_cat, values=CATEGORIES, state='readonly', width=12, font=FONT_SMALL)
        cb.pack(side='left')
        cb.bind('<<ComboboxSelected>>', lambda _: self._refresh())
        self.count_var = tk.StringVar()
        tk.Label(bar, textvariable=self.count_var, font=FONT_SMALL, bg=T['bg'], fg=T['muted']).pack(side='right', padx=8)

        # Column header
        hdr = tk.Frame(parent, bg=T['card'], highlightbackground=T['border'], highlightthickness=1)
        hdr.pack(fill='x', padx=12, pady=(0,1))
        for col, w in [('Site / App',22),('Username',20),('Category',12),('Strength',11),('Created',15)]:
            tk.Label(hdr, text=col, font=FONT_TINY, bg=T['card'], fg=T['muted'], width=w, anchor='w').pack(side='left', padx=8, pady=6)

        # Treeview
        tv_wrap = tk.Frame(parent, bg=T['bg']); tv_wrap.pack(fill='both', expand=True, padx=12, pady=(0,8))
        self.tree = ttk.Treeview(tv_wrap, columns=('site','user','cat','str','created'),
                                  show='headings', style='Vault.Treeview', selectmode='browse')
        vsb = ttk.Scrollbar(tv_wrap, orient='vertical', command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)
        for col, label, w in [('site','Site / App',210),('user','Username',200),('cat','Category',110),('str','Strength',100),('created','Created',140)]:
            self.tree.heading(col, text=label, anchor='w')
            self.tree.column(col, width=w, minwidth=70, anchor='w')
        self.tree.pack(side='left', fill='both', expand=True)
        vsb.pack(side='right', fill='y')
        self.tree.bind('<<TreeviewSelect>>', self._on_select)
        self.tree.bind('<Double-1>',         self._on_double_click)
        self.tree.bind('<Delete>',           lambda _: self._delete_selected())

    def _setup_styles(self):
        T = self._theme
        st = ttk.Style(self); st.theme_use('clam')
        st.configure('Vault.Treeview', background=T['card'], fieldbackground=T['card'],
                     foreground=T['text'], font=FONT_BODY, rowheight=36, borderwidth=0)
        st.configure('Vault.Treeview.Heading', background=T['card'], foreground=T['muted'],
                     font=FONT_TINY, relief='flat')
        st.map('Vault.Treeview', background=[('selected',T['accent'])],
               foreground=[('selected','#ffffff')])
        st.configure('TScrollbar', background=T['bg3'], troughcolor=T['bg3'], borderwidth=0, arrowsize=11)
        st.configure('TCombobox', fieldbackground=T['input_bg'], background=T['input_bg'], foreground=T['text'])
        self.tree.tag_configure('strong', foreground=T['strong'])
        self.tree.tag_configure('medium', foreground=T['medium'])
        self.tree.tag_configure('weak',   foreground=T['weak'])
        self.tree.tag_configure('alt',    background=T['row_alt'])

    # ── Detail panel ─────────────────────────────────────────────────────────
    def _build_detail_panel(self):
        T = self._theme
        dp = self._detail_frame
        for w in dp.winfo_children(): w.destroy()

        tk.Label(dp, text='Details', font=FONT_H3, bg=T['bg2'], fg=T['text']).pack(anchor='w', padx=16, pady=(16,3))
        tk.Frame(dp, bg=T['sep'], height=1).pack(fill='x', padx=16, pady=4)

        if not self._selected_id:
            tk.Label(dp, text='Select an entry\nto see details.', font=FONT_SMALL,
                     bg=T['bg2'], fg=T['muted'], justify='center').pack(expand=True)
            return

        entry = core.get_by_id(self._selected_id)
        if not entry: self._selected_id = None; return

        # Avatar + name + category
        av = tk.Label(dp, text=entry['site'][0].upper(), font=('Segoe UI',18,'bold'),
                      bg=T['accent'], fg='#fff', width=3, height=1)
        av.pack(pady=(10,5))
        tk.Label(dp, text=entry['site'], font=FONT_H3, bg=T['bg2'], fg=T['text']).pack()
        meta = CATEGORY_META.get(entry.get('category','General'), CATEGORY_META['General'])
        tk.Label(dp, text=entry.get('category','General'), font=FONT_TINY,
                 bg=meta['bg'], fg=meta['fg'], padx=10, pady=2).pack(pady=(2,10))
        tk.Frame(dp, bg=T['sep'], height=1).pack(fill='x', padx=16, pady=4)

        def field(label, value, copyable=True, mono=False):
            tk.Label(dp, text=label, font=FONT_TINY, bg=T['bg2'], fg=T['muted']).pack(anchor='w', padx=16, pady=(7,0))
            row = tk.Frame(dp, bg=T['bg2']); row.pack(fill='x', padx=16)
            font = FONT_MONO if mono else FONT_SMALL
            tk.Label(row, text=value, font=font, bg=T['bg2'], fg=T['text'],
                     anchor='w', wraplength=200).pack(side='left', fill='x', expand=True)
            if copyable:
                cl = tk.Label(row, text='[copy]', font=FONT_TINY, bg=T['bg2'], fg=T['accent'], cursor='hand2')
                cl.pack(side='right')
                cl.bind('<Button-1>', lambda e, v=value: self._copy_val(v))

        field('Username / Email', entry.get('username','—'))

        # Password with show/hide
        pw = entry.get('password_plain','')
        tk.Label(dp, text='Password', font=FONT_TINY, bg=T['bg2'], fg=T['muted']).pack(anchor='w', padx=16, pady=(7,0))
        pw_row = tk.Frame(dp, bg=T['bg2']); pw_row.pack(fill='x', padx=16)
        self._pw_shown = False
        self._pw_lbl_var = tk.StringVar(value='* * * * * * *')
        tk.Label(pw_row, textvariable=self._pw_lbl_var, font=FONT_MONO,
                 bg=T['bg2'], fg=T['text'], anchor='w').pack(side='left', fill='x', expand=True)
        def toggle_pw():
            self._pw_shown = not self._pw_shown
            self._pw_lbl_var.set(pw if self._pw_shown else '* * * * * * *')
            show_btn.config(text='Hide' if self._pw_shown else 'Show')
        show_btn = tk.Label(pw_row, text='Show', font=FONT_TINY, bg=T['bg2'], fg=T['accent'], cursor='hand2')
        show_btn.pack(side='right', padx=2)
        show_btn.bind('<Button-1>', lambda e: toggle_pw())
        cp = tk.Label(pw_row, text='[copy]', font=FONT_TINY, bg=T['bg2'], fg=T['accent'], cursor='hand2')
        cp.pack(side='right')
        cp.bind('<Button-1>', lambda e: self._copy_val(pw))

        # Strength bar
        r_str = core.check_strength(pw)
        sc = T[r_str['color_key']]
        tk.Label(dp, text=f"Strength: {r_str['label']}  ({r_str['score']}/100)",
                 font=FONT_TINY, bg=T['bg2'], fg=sc).pack(anchor='w', padx=16, pady=(4,0))
        bf = tk.Frame(dp, bg=T['bg3'], height=4); bf.pack(fill='x', padx=16, pady=(2,8))
        tk.Frame(bf, bg=sc, height=4).place(relwidth=r_str['bar_pct'], relheight=1.0)

        if entry.get('url'):   field('URL', entry['url'])
        if entry.get('notes'): field('Notes', entry['notes'], copyable=False)
        tk.Label(dp, text=f"Created: {entry.get('created_at','')[:10]}",
                 font=FONT_TINY, bg=T['bg2'], fg=T['muted']).pack(anchor='w', padx=16, pady=(8,0))
        tk.Label(dp, text=f"Updated: {entry.get('updated_at','')[:10]}",
                 font=FONT_TINY, bg=T['bg2'], fg=T['muted']).pack(anchor='w', padx=16)

        if entry.get('url'):
            tk.Frame(dp, bg=T['sep'], height=1).pack(fill='x', padx=16, pady=8)
            tk.Button(dp, text='Open in Browser', command=lambda: webbrowser.open(entry['url']),
                      bg=T['bg3'], fg=T['accent'], font=FONT_SMALL,
                      relief='flat', cursor='hand2', pady=6).pack(fill='x', padx=16)

        tk.Frame(dp, bg=T['sep'], height=1).pack(fill='x', padx=16, pady=8)
        bf2 = tk.Frame(dp, bg=T['bg2']); bf2.pack(fill='x', padx=16, pady=(0,12))
        tk.Button(bf2, text='Edit Entry', command=self._edit_selected,
                  bg=T['accent'], fg='#fff', font=FONT_BODY_B,
                  relief='flat', cursor='hand2', pady=7).pack(fill='x', pady=3)
        tk.Button(bf2, text='Delete Entry', command=self._delete_selected,
                  bg='#2A1A1A', fg=T['danger'], font=FONT_BODY,
                  relief='flat', cursor='hand2', pady=7).pack(fill='x', pady=3)

    # ── Data ─────────────────────────────────────────────────────────────────
    def _refresh(self):
        search = self.search_var.get() if hasattr(self,'search_var') else ''
        cat    = self.filter_cat.get() if hasattr(self,'filter_cat') else 'All'
        if self._active_category != 'All':
            cat = self._active_category
        entries = core.get_all(search=search, category=cat)
        self.count_var.set(f'{len(entries)} entr{"y" if len(entries)==1 else "ies"}')
        for row in self.tree.get_children(): self.tree.delete(row)
        for i, e in enumerate(entries):
            r = core.check_strength(e.get('password_plain',''))
            tags = [r['color_key']]
            if i % 2: tags.append('alt')
            created = e.get('created_at','')[:16].replace('T','  ')
            self.tree.insert('','end', iid=e['id'], tags=tags, values=(
                e.get('site',''), e.get('username',''), e.get('category',''), r['label'], created))
        if self._selected_id and self.tree.exists(self._selected_id):
            self.tree.selection_set(self._selected_id)
        self._build_sidebar()
        self.status_var.set(f'{len(entries)} entries shown  |  Total: {core.count()}')

    def _set_category(self, cat):
        self._active_category = cat
        if hasattr(self,'filter_cat'): self.filter_cat.set(cat)
        self._refresh()

    def _on_select(self, _=None):
        sel = self.tree.selection()
        self._selected_id = sel[0] if sel else None
        self._build_detail_panel()

    def _on_double_click(self, event):
        item = self.tree.identify_row(event.y)
        if item:
            e = core.get_by_id(item)
            if e and e.get('url'): webbrowser.open(e['url'])

    # ── CRUD ─────────────────────────────────────────────────────────────────
    def _open_add(self):
        if self._session_locked: return
        EntryDialog(self, self._theme, on_save=self._save_new)
    def _save_new(self, d):   core.add_entry(**d); self._refresh(); self._show_toast(f"Saved: {d['site']}")
    def _edit_selected(self):
        if self._session_locked: return
        if not self._selected_id: return
        e = core.get_by_id(self._selected_id)
        if e: EntryDialog(self, self._theme, on_save=self._save_edit, entry=e)
    def _save_edit(self, d):
        if self._selected_id:
            core.update_entry(self._selected_id, **d); self._refresh(); self._build_detail_panel(); self._show_toast('Entry updated.')
    def _delete_selected(self):
        if self._session_locked: return          # guard before dialog opens
        if not self._selected_id: return
        e = core.get_by_id(self._selected_id)
        if not e: return
        confirmed = confirm_delete(self, self._theme, e['site'])
        # Re-check lock: timer may have fired while the dialog was open
        if self._session_locked: return
        if confirmed:
            core.delete_entry(self._selected_id); self._selected_id = None
            self._refresh(); self._build_detail_panel(); self._show_toast('Deleted.')

    def _copy_val(self, value):
        """Copy a sensitive value and start a visible 30-s clipboard-clear countdown."""
        self.clipboard_clear()
        self.clipboard_append(value)
        self._show_toast(f'Copied!  Clipboard clears in {CLIPBOARD_CLEAR_DELAY}s.')
        # Cancel any existing countdown so we can restart it
        if self._clipboard_timer is not None:
            try:
                self.after_cancel(self._clipboard_timer)
            except Exception:
                pass
            self._clipboard_timer = None
        self._clipboard_remaining = CLIPBOARD_CLEAR_DELAY
        self._show_clip_countdown()   # make label visible
        self._tick_clipboard()        # kick off per-second ticks

    def _show_clip_countdown(self):
        """Make the clipboard countdown visible in the topbar."""
        if hasattr(self, '_clip_lbl') and hasattr(self, '_clip_sep'):
            self._clip_sep.pack(side='right', padx=4)
            self._clip_lbl.pack(side='right', padx=(0, 2))

    def _hide_clip_countdown(self):
        """Hide the clipboard countdown from the topbar."""
        if hasattr(self, '_clip_lbl') and hasattr(self, '_clip_sep'):
            self._clip_lbl.pack_forget()
            self._clip_sep.pack_forget()

    def _tick_clipboard(self):
        """Called every second to update the clipboard countdown label."""
        # If the window has been destroyed, stop silently
        try:
            if not self.winfo_exists():
                return
        except Exception:
            return
        secs = self._clipboard_remaining
        if secs <= 0:
            # Time is up — overwrite clipboard with empty string
            try:
                self.clipboard_clear()
                self.clipboard_append('')   # overwrite, not just clear
            except Exception:
                pass
            self._clipboard_timer     = None
            self._clipboard_remaining = 0
            self._hide_clip_countdown()
            self._show_toast('Clipboard cleared for your security.', ms=3500)
            return
        # Update label text
        m, s = divmod(secs, 60)
        if hasattr(self, '_clip_lbl'):
            self._clip_lbl.config(text=f'Clipboard clears in {m}:{s:02d}')
        self._clipboard_remaining -= 1
        self._clipboard_timer = self.after(1000, self._tick_clipboard)

    # ── Features ─────────────────────────────────────────────────────────────
    def _open_health(self):
        if self._session_locked: return
        HealthDialog(self, self._theme)
    def _open_generator(self):
        if self._session_locked: return
        GeneratorDialog(self, self._theme)
    def _open_export(self):
        if self._session_locked: return
        ExportImportDialog(self, self._theme, 'export')
    def _open_import(self):
        if self._session_locked: return
        ExportImportDialog(self, self._theme, 'import')
    def _open_change_pw(self):
        if self._session_locked: return
        ChangePasswordDialog(self, self._theme)

    # ── Session / Lock ────────────────────────────────────────────────────────
    def _reset_inactivity_timer(self):
        """Reset the 2-minute inactivity watchdog AND the visible countdown."""
        if self._session_locked:
            return  # Don't start timer while locked

        # Cancel any pending session lock job
        if self._inactivity_job is not None:
            try:
                self.after_cancel(self._inactivity_job)
            except Exception:
                pass
            self._inactivity_job = None

        # Schedule a new lock job for SESSION_TIMEOUT seconds
        delay_ms = SESSION_TIMEOUT * 1000
        self._inactivity_job = self.after(delay_ms, self._lock_session)

        # Reset and restart the visible countdown display
        self._autolock_remaining = SESSION_TIMEOUT
        if self._autolock_tick_job is not None:
            try:
                self.after_cancel(self._autolock_tick_job)
            except Exception:
                pass
            self._autolock_tick_job = None
        self._tick_autolock_display()

    def _tick_autolock_display(self):
        """Tick the auto-lock countdown label once per second."""
        try:
            if not self.winfo_exists():
                return
        except Exception:
            return
        if self._session_locked:
            return  # paused while locked; _reset_inactivity_timer restarts it
        secs = max(self._autolock_remaining, 0)
        m, s = divmod(secs, 60)
        label_text = f'{m}:{s:02d}' if m > 0 else f'{s}s'
        if hasattr(self, 'timer_label'):
            try:
                self.timer_label.config(text=label_text)
            except Exception:
                return
        if self._autolock_remaining > 0:
            self._autolock_remaining -= 1
            self._autolock_tick_job = self.after(1000, self._tick_autolock_display)
        else:
            self._autolock_tick_job = None

    def _on_focus_out(self, event):
        """Lock when focus leaves the entire application to the OS.

        We must NOT lock when focus moves from the main window to one of our
        own Toplevel child dialogs (e.g. Confirm Delete, Add/Edit, Generator).
        In that case focus_get() returns None on the root window but the
        child Toplevel holds the focus — check for any living children first.
        """
        # If any child Toplevel is currently open and visible, focus is
        # simply inside that dialog — do not lock.
        for child in self.winfo_children():
            if isinstance(child, tk.Toplevel) and child.winfo_exists() and child.winfo_viewable():
                return
        # True OS-level focus loss: lock the session.
        focused = self.focus_get()
        if focused is None:
            self._lock_session()

    def _clear_sensitive_ui(self):
        """Overwrite any visible password text in the detail panel before locking."""
        try:
            if hasattr(self, '_pw_lbl_var'):
                self._pw_lbl_var.set('* * * * * * *')
            if hasattr(self, '_pw_shown'):
                self._pw_shown = False
        except Exception:
            pass

    def _lock_session(self):
        """Mark the session as locked, clear sensitive UI, and show the lock screen."""
        if self._session_locked:
            return
        self._session_locked = True

        # Stop the inactivity timer while locked
        if self._inactivity_job is not None:
            try:
                self.after_cancel(self._inactivity_job)
            except Exception:
                pass
            self._inactivity_job = None

        # Stop the visible countdown tick
        if self._autolock_tick_job is not None:
            try:
                self.after_cancel(self._autolock_tick_job)
            except Exception:
                pass
            self._autolock_tick_job = None
        if hasattr(self, 'timer_label'):
            try:
                self.timer_label.config(text='Locked')
            except Exception:
                pass

        # ── Close every open child Toplevel (dialogs, toasts, etc.) ──────────
        # This ensures NO dialog window can remain visible on top of the lock
        # overlay, regardless of how the lock was triggered (timer or FocusOut).
        for child in list(self.winfo_children()):
            if isinstance(child, tk.Toplevel):
                try:
                    if child.winfo_exists():
                        child.destroy()
                except Exception:
                    pass

        self._clear_sensitive_ui()
        self._show_lock_overlay()

    def _show_lock_overlay(self):
        """Cover the entire vault window with an opaque lock screen.

        Uses a full-window tk.Frame (place geometry manager at 100 % size)
        so vault contents are completely hidden — no Toplevel that can be
        moved aside or dismissed.
        Enforces MAX_LOGIN_ATTEMPTS (3) wrong tries then LOCKOUT_SECONDS (60 s)
        wait with a live MM:SS countdown before Unlock re-enables.
        """
        if self._lock_overlay is not None:
            return  # already showing
        T = self._theme

        # Full-window opaque cover — sits on top of everything
        overlay = tk.Frame(self, bg=T['bg'])
        overlay.place(x=0, y=0, relwidth=1.0, relheight=1.0)
        overlay.lift()  # raise above all sibling widgets
        self._lock_overlay = overlay

        # Centred card (slightly taller to fit countdown message)
        card = tk.Frame(overlay, bg=T['card'],
                        highlightbackground=T['border'], highlightthickness=1,
                        padx=30, pady=26)
        card.place(relx=0.5, rely=0.5, anchor='center', width=400, height=320)

        tk.Label(card, text='\U0001F512  Session Locked', font=FONT_H2,
                 bg=T['card'], fg=T['text']).pack(pady=(0, 6))
        tk.Label(card, text='Enter your master password to continue.',
                 font=FONT_SMALL, bg=T['card'], fg=T['muted'],
                 wraplength=320).pack(pady=(0, 14))

        msg_var = tk.StringVar()
        pw_var  = tk.StringVar()

        pf = tk.Frame(card, bg=T['input_bg'],
                      highlightbackground=T['input_border'], highlightthickness=1)
        pf.pack(fill='x', pady=(0, 4))
        pe = tk.Entry(pf, textvariable=pw_var, show='*', font=FONT_BODY,
                      bg=T['input_bg'], fg=T['text'],
                      insertbackground=T['text'], relief='flat', bd=0)
        pe.pack(fill='x', padx=10, ipady=10)
        pe.focus_set()

        tk.Label(card, textvariable=msg_var, font=FONT_SMALL,
                 bg=T['card'], fg=T['danger']).pack(pady=4)

        # mutable lockout-tick state
        state = {'lockout_job': None}

        def _disable_input():
            pe.config(state='disabled')
            unlock_btn.config(state='disabled', cursor='')

        def _enable_input():
            pe.config(state='normal')
            unlock_btn.config(state='normal', cursor='hand2')
            pw_var.set('')
            pe.focus_set()

        def _tick_lockout(secs_left):
            try:
                if not overlay.winfo_exists():
                    return
            except Exception:
                return
            if secs_left <= 0:
                msg_var.set('Lockout over — you may try again.')
                _enable_input()
                state['lockout_job'] = None
                return
            m, s = divmod(secs_left, 60)
            label = f'{m}:{s:02d}' if m > 0 else f'{secs_left}s'
            msg_var.set(f'\U0001F6AB Too many attempts — locked for {label}')
            state['lockout_job'] = self.after(1000, _tick_lockout, secs_left - 1)

        def _start_lockout():
            _disable_input()
            secs = core.lockout_remaining() or LOCKOUT_SECONDS
            _tick_lockout(secs)

        def unlock():
            # If core already has an active lockout, sync the display
            remaining = core.lockout_remaining()
            if remaining > 0:
                if state['lockout_job'] is None:
                    _disable_input()
                    _tick_lockout(remaining)
                return
            if core.verify_password(pw_var.get()):
                if state['lockout_job'] is not None:
                    try:
                        self.after_cancel(state['lockout_job'])
                    except Exception:
                        pass
                self._session_locked = False
                overlay.destroy()
                self._lock_overlay = None
                self._reset_inactivity_timer()
            else:
                att = core.attempts_remaining()
                if att <= 0:
                    _start_lockout()
                else:
                    plural = 's' if att != 1 else ''
                    msg_var.set(f'Wrong password — {att} attempt{plural} left.')
                    pw_var.set('')
                    pe.focus_set()

        pe.bind('<Return>', lambda _: unlock())
        unlock_btn = tk.Button(card, text='Unlock', command=unlock,
                               bg=T['accent'], fg='#fff', font=FONT_BODY_B,
                               relief='flat', cursor='hand2', pady=8)
        unlock_btn.pack(fill='x', pady=(4, 4))
        tk.Button(card, text='Logout',
                  command=lambda: (overlay.destroy(), self._logout()),
                  bg='#7B0000', fg='#FFAAAA', font=FONT_BODY,
                  relief='flat', cursor='hand2', pady=7).pack(fill='x')

        # If core is already in lockout when the overlay opens, show it immediately
        if core.lockout_remaining() > 0:
            _start_lockout()

    # ── Theme ─────────────────────────────────────────────────────────────────
    def _toggle_theme(self):
        self._theme = DARK if self._theme is LIGHT else LIGHT
        for w in self.winfo_children(): w.destroy()
        self._build_ui(); self._setup_styles(); self._refresh()

    # ── Sidebar toggle ────────────────────────────────────────────────────────────────────────────
    def _toggle_sidebar(self):
        """Show/hide the sidebar with a guaranteed pack-based toggle."""
        if not hasattr(self, '_sidebar_visible'):
            self._sidebar_visible = True
        if self._sidebar_visible:
            self._sidebar_frame.pack_forget()
            self._sidebar_visible = False
        else:
            # Re-pack to the left, before the PanedWindow
            self._sidebar_frame.pack(side='left', fill='y',
                                     before=self._paned)
            self._sidebar_visible = True

    # ── Toast ─────────────────────────────────────────────────────────────────
    def _show_toast(self, msg, ms=2500):
        T = self._theme
        t = tk.Toplevel(self)
        t.overrideredirect(True)
        t.configure(bg=T['accent'])
        t.attributes('-topmost', True)
        self.update_idletasks()
        x = self.winfo_rootx() + self.winfo_width()  - 310
        y = self.winfo_rooty() + self.winfo_height() - 60
        t.geometry(f'295x36+{x}+{y}')
        tk.Label(t, text=msg, font=FONT_SMALL, bg=T['accent'], fg='#fff', padx=14).pack(expand=True)
        self.after(ms, lambda: t.destroy() if t.winfo_exists() else None)
        self.status_var.set(msg)

    # ── Logout / Close ────────────────────────────────────────────────────────
    def _logout(self):
        self.destroy()
        from ui.login_ui import LoginUI
        login = LoginUI(); login.mainloop()
        if getattr(login, '_result_password', None):
            AppUI(login._result_password).mainloop()

    def _on_close(self):
        # Cancel all pending after() jobs
        for job in [self._clipboard_timer, self._inactivity_job, self._autolock_tick_job]:
            if job is not None:
                try:
                    self.after_cancel(job)
                except Exception:
                    pass
        self.destroy()
