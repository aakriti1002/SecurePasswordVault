"""ui/dialogs.py — All popup dialogs. Windows-safe."""
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import webbrowser
import core
from utils.constants import *

def _inp(parent, var, show='', T=None):
    T = T or LIGHT
    f = tk.Frame(parent, bg=T['input_bg'], highlightbackground=T['input_border'], highlightthickness=1)
    e = tk.Entry(f, textvariable=var, show=show, font=FONT_BODY, bg=T['input_bg'], fg=T['text'], insertbackground=T['text'], relief='flat', bd=0)
    e.pack(fill='x', padx=(10,10), ipady=9)
    return f, e

def _btn(parent, text, cmd, T, bg_key='accent', fg='#fff'):
    bg = T[bg_key]
    b = tk.Button(parent, text=text, command=cmd, bg=bg, fg=fg, font=FONT_BODY_B, relief='flat', cursor='hand2', bd=0, activebackground=T['accent2'], activeforeground='#fff', padx=10, pady=5)
    b.bind('<Enter>', lambda _: b.config(bg=T['accent2']))
    b.bind('<Leave>', lambda _: b.config(bg=bg))
    return b

def _sep(parent, T):
    tk.Frame(parent, bg=T['sep'], height=1).pack(fill='x', padx=22, pady=8)

# ── Entry Dialog ──────────────────────────────────────────────────────────────
class EntryDialog(tk.Toplevel):
    CATS = ['General','Social','Banking','Work','Shopping','College','Email','Gaming','Other']

    def __init__(self, parent, T, on_save, entry=None):
        super().__init__(parent)
        self.T = T; self.on_save = on_save; self.entry = entry
        self.title('Edit Password' if entry else 'Add Password')
        self.configure(bg=T['card'])
        self.geometry('470x650')
        self.resizable(True, True)
        self.minsize(400, 580)
        self.grab_set()
        px = parent.winfo_rootx()+parent.winfo_width()//2
        py = parent.winfo_rooty()+parent.winfo_height()//2
        self.geometry(f'+{px-235}+{max(20,py-325)}')
        self._build()

    def _build(self):
        T = self.T; e = self.entry or {}
        tk.Label(self, text='Edit Password' if e else 'Add New Password', font=FONT_H2, bg=T['card'], fg=T['text']).pack(anchor='w', padx=22, pady=(18,2))
        _sep(self, T)
        def field(lbl, attr, default=''):
            tk.Label(self, text=lbl, font=FONT_SMALL, bg=T['card'], fg=T['text2']).pack(anchor='w', padx=22)
            var = tk.StringVar(value=default); setattr(self, attr, var)
            f, en = _inp(self, var, T=T); f.pack(fill='x', padx=22, pady=(3,9))
            return en
        field('Website / App Name *', 'site_var', e.get('site',''))
        field('URL  (double-click row to open)', 'url_var', e.get('url',''))
        field('Username / Email *', 'uname_var', e.get('username',''))
        # Password row
        tk.Label(self, text='Password *', font=FONT_SMALL, bg=T['card'], fg=T['text2']).pack(anchor='w', padx=22)
        self.pw_var = tk.StringVar(value=e.get('password_plain',''))
        row = tk.Frame(self, bg=T['card']); row.pack(fill='x', padx=22, pady=(3,0))
        pf = tk.Frame(row, bg=T['input_bg'], highlightbackground=T['input_border'], highlightthickness=1)
        pf.pack(side='left', fill='x', expand=True)
        self._pw_e = tk.Entry(pf, textvariable=self.pw_var, show='*', font=FONT_BODY, bg=T['input_bg'], fg=T['text'], insertbackground=T['text'], relief='flat', bd=0)
        self._pw_e.pack(side='left', fill='x', expand=True, padx=(10,0), ipady=9)
        eye = tk.Button(pf, text='Show', font=FONT_TINY, bg=T['input_bg'], fg=T['muted'], relief='flat', bd=0, cursor='hand2', command=lambda: self._toggle_eye(eye))
        eye.pack(side='right', padx=6)
        tk.Button(row, text='Generate', font=FONT_TINY, bg=T['bg3'], fg=T['accent'], relief='flat', cursor='hand2', command=self._gen, padx=6, pady=6).pack(side='right', padx=(6,0))
        # Strength
        self.str_lbl = tk.Label(self, text='', font=FONT_SMALL, bg=T['card'], fg=T['muted'])
        self.str_lbl.pack(anchor='w', padx=22, pady=(4,0))
        self.str_cv = tk.Canvas(self, height=5, bg=T['bg3'], highlightthickness=0)
        self.str_cv.pack(fill='x', padx=22, pady=(2,9))
        self._sr = self.str_cv.create_rectangle(0,0,0,5, fill=T['weak'], width=0)
        self.pw_var.trace_add('write', self._str)
        # Category
        tk.Label(self, text='Category', font=FONT_SMALL, bg=T['card'], fg=T['text2']).pack(anchor='w', padx=22)
        self.cat_var = tk.StringVar(value=e.get('category','General'))
        cb = ttk.Combobox(self, textvariable=self.cat_var, values=self.CATS, state='readonly', font=FONT_BODY)
        cb.pack(fill='x', padx=22, ipady=6, pady=(3,9))
        field('Notes  (optional)', 'notes_var', e.get('notes',''))
        _sep(self, T)
        br = tk.Frame(self, bg=T['card']); br.pack(fill='x', padx=22, pady=(0,14))
        _btn(br, 'Cancel', self.destroy, T, bg_key='bg3', fg=T['text2']).pack(side='right', padx=(6,0))
        _btn(br, 'Save', self._save, T).pack(side='right')
        if self.pw_var.get(): self._str()

    def _toggle_eye(self, btn):
        s = self._pw_e.cget('show') == ''
        self._pw_e.config(show='*' if s else '')
        btn.config(text='Hide' if not s else 'Show')

    def _gen(self):
        pw = core.generate_password(16, symbols=True, digits=True, upper=True)
        self.pw_var.set(pw); self._pw_e.config(show='')

    def _str(self, *_):
        T = self.T; pw = self.pw_var.get()
        if not pw:
            self.str_lbl.config(text=''); self.str_cv.coords(self._sr,0,0,0,5); return
        r = core.check_strength(pw); c = T[r['color_key']]
        self.str_lbl.config(text=f"Strength: {r['label']}  ({r['score']}/100)", fg=c)
        self.str_cv.update_idletasks()
        w = int((self.str_cv.winfo_width() or 420)*r['bar_pct'])
        self.str_cv.coords(self._sr,0,0,w,5); self.str_cv.itemconfig(self._sr, fill=c)

    def _save(self):
        site = self.site_var.get().strip(); pw = self.pw_var.get()
        if not site:
            messagebox.showerror('Error','Site name is required.',parent=self); return
        if not pw:
            messagebox.showerror('Error','Password is required.',parent=self); return
        self.on_save({'site':site,'username':self.uname_var.get().strip(),'password':pw,
                      'category':self.cat_var.get(),'notes':self.notes_var.get().strip(),
                      'url':self.url_var.get().strip()}); self.destroy()

class ConfirmDeleteDialog(tk.Toplevel):
    """Custom delete-confirmation dialog (replaces native messagebox so it
    lives in winfo_children() and can be closed by the session-lock mechanism)."""
    def __init__(self, parent, T, name):
        super().__init__(parent)
        self.result = False
        self.title('Confirm Delete')
        self.configure(bg=T['card'])
        self.resizable(False, False)
        self.grab_set()
        self.protocol('WM_DELETE_WINDOW', self._no)

        # Centre over parent
        self.update_idletasks()
        W, H = 380, 190
        px = parent.winfo_rootx() + parent.winfo_width()  // 2
        py = parent.winfo_rooty() + parent.winfo_height() // 2
        self.geometry(f'{W}x{H}+{px - W//2}+{max(20, py - H//2)}')

        # Warning icon + message
        icon_row = tk.Frame(self, bg=T['card'])
        icon_row.pack(pady=(22, 0), padx=24, fill='x')
        tk.Label(icon_row, text='⚠', font=('Segoe UI', 22),
                 bg=T['card'], fg='#E8890C').pack(side='left', padx=(0, 12))
        tk.Label(icon_row,
                 text=f'Delete password for "{name}"?\nThis cannot be undone.',
                 font=FONT_BODY, bg=T['card'], fg=T['text'],
                 justify='left', wraplength=290).pack(side='left', anchor='w')

        # Buttons
        btn_row = tk.Frame(self, bg=T['card'])
        btn_row.pack(fill='x', padx=24, pady=(18, 16))
        tk.Button(btn_row, text='No', command=self._no,
                  bg=T['bg3'], fg=T['text'], font=FONT_BODY_B,
                  relief='flat', cursor='hand2', padx=20, pady=7
                  ).pack(side='right', padx=(6, 0))
        tk.Button(btn_row, text='Yes, Delete', command=self._yes,
                  bg=T.get('danger', '#C0392B'), fg='#fff', font=FONT_BODY_B,
                  relief='flat', cursor='hand2', padx=20, pady=7
                  ).pack(side='right')

        self.wait_window()   # blocks until destroyed; after() callbacks still fire

    def _yes(self):
        self.result = True
        self.destroy()

    def _no(self):
        self.result = False
        self.destroy()


def confirm_delete(parent, T, name):
    """Show a themed delete-confirmation dialog.
    Returns True if the user confirmed, False otherwise."""
    dlg = ConfirmDeleteDialog(parent, T, name)
    return dlg.result

# ── Generator Dialog ──────────────────────────────────────────────────────────
class GeneratorDialog(tk.Toplevel):
    def __init__(self, parent, T, on_use=None):
        super().__init__(parent); self.T=T; self.on_use=on_use
        self.title('Password Generator'); self.configure(bg=T['card'])
        self.geometry('420x400'); self.resizable(True,True); self.minsize(360,360); self.grab_set()
        px=parent.winfo_rootx()+parent.winfo_width()//2; py=parent.winfo_rooty()+parent.winfo_height()//2
        self.geometry(f'+{px-210}+{max(20,py-200)}'); self._build()

    def _build(self):
        T=self.T
        tk.Label(self,text='Password Generator',font=FONT_H2,bg=T['card'],fg=T['text']).pack(anchor='w',padx=22,pady=(18,2))
        _sep(self,T)
        lr=tk.Frame(self,bg=T['card']); lr.pack(fill='x',padx=22,pady=4)
        tk.Label(lr,text='Length:',font=FONT_SMALL,bg=T['card'],fg=T['text2']).pack(side='left')
        self.lv=tk.Label(lr,text='16',font=FONT_BODY_B,bg=T['card'],fg=T['accent']); self.lv.pack(side='right')
        self.len_var=tk.IntVar(value=16)
        tk.Scale(self,from_=8,to=40,orient='horizontal',variable=self.len_var,bg=T['card'],fg=T['text'],troughcolor=T['bg3'],highlightthickness=0,showvalue=False,command=lambda v:self.lv.config(text=v)).pack(fill='x',padx=22,pady=(0,10))
        self.sym=tk.BooleanVar(value=True); self.dig=tk.BooleanVar(value=True); self.upp=tk.BooleanVar(value=True)
        for txt,var in [('Include Symbols  (!@#$%^&*)',self.sym),('Include Digits    (0–9)',self.dig),('Include Uppercase (A–Z)',self.upp)]:
            tk.Checkbutton(self,text=txt,variable=var,bg=T['card'],fg=T['text'],font=FONT_BODY,selectcolor=T['bg3'],activebackground=T['card'],activeforeground=T['text']).pack(anchor='w',padx=22,pady=2)
        _sep(self,T)
        self.rv=tk.StringVar()
        rf=tk.Frame(self,bg=T['input_bg'],highlightbackground=T['border'],highlightthickness=1); rf.pack(fill='x',padx=22)
        tk.Entry(rf,textvariable=self.rv,font=FONT_MONO,state='readonly',readonlybackground=T['input_bg'],fg=T['text'],relief='flat',bd=0).pack(fill='x',padx=10,ipady=10)
        br=tk.Frame(self,bg=T['card']); br.pack(fill='x',padx=22,pady=12)
        _btn(br,'Generate',self._gen,T).pack(side='left')
        _btn(br,'Copy',self._copy,T,bg_key='accent2').pack(side='left',padx=6)
        if self.on_use: _btn(br,'Use This',self._use,T,bg_key='success').pack(side='left')
        _btn(br,'Close',self.destroy,T,bg_key='bg3',fg=T['text2']).pack(side='right')
        self._gen()

    def _gen(self):
        self.rv.set(core.generate_password(self.len_var.get(),self.sym.get(),self.dig.get(),self.upp.get()))
    def _copy(self):
        pw=self.rv.get()
        if pw: self.clipboard_clear();self.clipboard_append(pw);messagebox.showinfo('Copied','Password copied!',parent=self)
    def _use(self):
        if self.on_use: self.on_use(self.rv.get())
        self.destroy()

# ── Change Password Dialog ────────────────────────────────────────────────────
class ChangePasswordDialog(tk.Toplevel):
    def __init__(self, parent, T, on_changed=None):
        super().__init__(parent); self.T=T; self.on_changed=on_changed
        self.title('Change Master Password'); self.configure(bg=T['card'])
        self.geometry('400x380'); self.resizable(True,True); self.grab_set()
        px=parent.winfo_rootx()+parent.winfo_width()//2; py=parent.winfo_rooty()+parent.winfo_height()//2
        self.geometry(f'+{px-200}+{max(20,py-190)}'); self._build()

    def _build(self):
        T=self.T
        tk.Label(self,text='Change Master Password',font=FONT_H2,bg=T['card'],fg=T['text']).pack(anchor='w',padx=22,pady=(18,2))
        _sep(self,T)
        self.old_var=tk.StringVar(); self.new_var=tk.StringVar(); self.conf_var=tk.StringVar()
        for lbl,attr in [('Current Password','old_var'),('New Password','new_var'),('Confirm New','conf_var')]:
            tk.Label(self,text=lbl,font=FONT_SMALL,bg=T['card'],fg=T['text2']).pack(anchor='w',padx=22)
            f,_=_inp(self,getattr(self,attr),show='*',T=T); f.pack(fill='x',padx=22,pady=(3,10))
        self.msg_var=tk.StringVar()
        tk.Label(self,textvariable=self.msg_var,font=FONT_SMALL,bg=T['card'],fg=T['danger'],wraplength=340).pack(padx=22)
        br=tk.Frame(self,bg=T['card']); br.pack(fill='x',padx=22,pady=14)
        _btn(br,'Cancel',self.destroy,T,bg_key='bg3',fg=T['text2']).pack(side='right',padx=(6,0))
        _btn(br,'Change Password',self._submit,T).pack(side='right')

    def _submit(self):
        old=self.old_var.get(); new=self.new_var.get(); conf=self.conf_var.get()
        if new!=conf: self.msg_var.set('Passwords do not match.'); return
        if core.check_strength(new)['score']<30: self.msg_var.set('New password too weak.'); return
        ok,msg=core.change_password(old,new)
        if ok: messagebox.showinfo('Success',msg,parent=self);(self.on_changed and self.on_changed());self.destroy()
        else: self.msg_var.set(msg)

# ── Export / Import Dialog ────────────────────────────────────────────────────
class ExportImportDialog(tk.Toplevel):
    def __init__(self, parent, T, mode='export'):
        super().__init__(parent); self.T=T; self.mode=mode
        self.title('Export Vault' if mode=='export' else 'Import Vault'); self.configure(bg=T['card'])
        self.geometry('440x360'); self.resizable(True,True); self.grab_set()
        px=parent.winfo_rootx()+parent.winfo_width()//2; py=parent.winfo_rooty()+parent.winfo_height()//2
        self.geometry(f'+{px-220}+{max(20,py-180)}'); self._build()

    def _build(self):
        T=self.T; is_exp=self.mode=='export'
        tk.Label(self,text='Export Vault' if is_exp else 'Import Vault',font=FONT_H2,bg=T['card'],fg=T['text']).pack(anchor='w',padx=22,pady=(18,2))
        _sep(self,T)
        tk.Label(self,text=('Export to .spv file. Add a password for extra protection.' if is_exp else 'Import a .spv backup. Merge or replace current vault.'),font=FONT_SMALL,bg=T['card'],fg=T['muted'],wraplength=390,justify='left').pack(anchor='w',padx=22,pady=(0,10))
        tk.Label(self,text='File Path',font=FONT_SMALL,bg=T['card'],fg=T['text2']).pack(anchor='w',padx=22)
        pr=tk.Frame(self,bg=T['card']); pr.pack(fill='x',padx=22,pady=(3,10))
        self.path_var=tk.StringVar()
        f,_=_inp(pr,self.path_var,T=T); f.pack(side='left',fill='x',expand=True)
        tk.Button(pr,text='Browse',command=self._browse,bg=T['bg3'],fg=T['text'],font=FONT_SMALL,relief='flat',cursor='hand2',padx=8,pady=8).pack(side='left',padx=(6,0))
        tk.Label(self,text='Password (optional)',font=FONT_SMALL,bg=T['card'],fg=T['text2']).pack(anchor='w',padx=22)
        self.pw_var=tk.StringVar()
        pf,_=_inp(self,self.pw_var,show='*',T=T); pf.pack(fill='x',padx=22,pady=(3,10))
        if not is_exp:
            self.merge_var=tk.BooleanVar(value=False)
            tk.Checkbutton(self,text='Merge with existing vault (instead of replacing)',variable=self.merge_var,bg=T['card'],fg=T['text'],font=FONT_SMALL,selectcolor=T['bg3'],activebackground=T['card']).pack(anchor='w',padx=22,pady=4)
        self.msg_var=tk.StringVar()
        tk.Label(self,textvariable=self.msg_var,font=FONT_SMALL,bg=T['card'],fg=T['danger'],wraplength=390).pack(padx=22,pady=4)
        br=tk.Frame(self,bg=T['card']); br.pack(fill='x',padx=22,pady=8)
        _btn(br,'Export' if is_exp else 'Import',self._submit,T).pack(side='left')
        _btn(br,'Close',self.destroy,T,bg_key='bg3',fg=T['text2']).pack(side='right')

    def _browse(self):
        if self.mode=='export': p=filedialog.asksaveasfilename(defaultextension='.spv',filetypes=[('Vault Backup','*.spv'),('All','*.*')],title='Save Backup')
        else: p=filedialog.askopenfilename(filetypes=[('Vault Backup','*.spv'),('All','*.*')],title='Open Backup')
        if p: self.path_var.set(p)

    def _submit(self):
        path=self.path_var.get().strip(); pw=self.pw_var.get()
        if not path: self.msg_var.set('Please select a file.'); return
        if self.mode=='export': ok,msg=core.export_vault(path,pw)
        else:
            merge=getattr(self,'merge_var',tk.BooleanVar(value=False)).get()
            ok,msg=core.import_vault(path,pw,merge)
        if ok: messagebox.showinfo('Done',msg,parent=self); self.destroy()
        else: self.msg_var.set(msg)

# ── Strength Report Dialog ──────────────────────────────────────────────────────
class HealthDialog(tk.Toplevel):
    # Fixed palette — looks correct in both light & dark themes
    NAVY    = '#1A2744'
    AMBER   = '#E8890C'
    TILE_BG_L   = '#EAECF0'   # light-mode tile bg
    TILE_BG_D   = '#21262D'   # dark-mode tile bg
    BANNER_BG_L = '#EEF7EE'
    BANNER_BG_D = '#162016'

    def __init__(self, parent, T):
        super().__init__(parent)
        self.T = T
        self._is_dark = (T.get('bg') == '#0D1117')   # detect dark theme

        self.title('Password Strength Report')
        self.configure(bg=T['bg'])
        self.resizable(False, False)
        self.grab_set()

        W, H = 580, 480
        self.update_idletasks()
        sw, sh = self.winfo_screenwidth(), self.winfo_screenheight()
        x = (sw - W) // 2
        y = (sh - H) // 2
        self.geometry(f'{W}x{H}+{x}+{y}')

        report = core.vault_health(core.get_all())
        self._build(report)

    # ── helpers ──────────────────────────────────────────────────────────────
    def _tile_bg(self):
        return self.TILE_BG_D if self._is_dark else self.TILE_BG_L

    def _banner_bg(self):
        return self.BANNER_BG_D if self._is_dark else self.BANNER_BG_L

    def _grade_color(self, grade):
        T = self.T
        return {'A': T['strong'], 'B': T['strong'],
                'C': T['medium'], 'D': T['weak'],  'F': T['weak']}.get(grade, T['text'])

    # ── main build ───────────────────────────────────────────────────────────
    def _build(self, r):
        T  = self.T
        BG = T['bg']

        # ── 1. HEADER ──────────────────────────────────────────────────────
        hdr = tk.Frame(self, bg=self.NAVY, height=80)
        hdr.pack(fill='x')
        hdr.pack_propagate(False)
        tk.Label(hdr, text='Password strength report',
                 font=('Segoe UI', 14, 'bold'), bg=self.NAVY, fg='#FFFFFF'
                 ).pack(anchor='w', padx=24, pady=(18, 0))
        tk.Label(hdr, text=f"Analysed {r['total']} passwords",
                 font=FONT_SMALL, bg=self.NAVY, fg='#8FA8C8'
                 ).pack(anchor='w', padx=24)

        # ── 2. BUTTONS  (pack BOTTOM first so body never hides them) ───────
        btn_row = tk.Frame(self, bg=BG)
        btn_row.pack(side='bottom', fill='x', padx=22, pady=18)

        # "View details" — solid navy
        tk.Button(btn_row, text='View details', command=lambda: self._show_details(r),
                  font=FONT_BODY_B, bg=self.NAVY, fg='#FFFFFF',
                  relief='flat', bd=0, cursor='hand2',
                  padx=24, pady=10, activebackground='#2A3A5E',
                  activeforeground='#FFFFFF'
                  ).pack(side='right', padx=(8, 0))

        # "Close" — outlined (border shim trick)
        cf = tk.Frame(btn_row, bg=T['border'], padx=1, pady=1)
        cf.pack(side='right')
        tk.Button(cf, text='Close', command=self.destroy,
                  font=FONT_BODY_B, bg=BG, fg=T['text'],
                  relief='flat', bd=0, cursor='hand2',
                  padx=24, pady=9, activebackground=T['bg3']
                  ).pack()

        # ── 3. BODY ────────────────────────────────────────────────────────
        body = tk.Frame(self, bg=BG)
        body.pack(fill='both', expand=True, padx=22, pady=(14, 0))

        # ── 3a. Score Row: Arc Ring  +  Score details ──────────────────────
        score_row = tk.Frame(body, bg=BG)
        score_row.pack(fill='x', pady=(0, 12))

        # Arc Ring canvas
        RW, RH = 120, 120
        cv = tk.Canvas(score_row, width=RW, height=RH, bg=BG, highlightthickness=0)
        cv.pack(side='left', padx=(0, 20))

        RING_W = 11
        M = 8               # margin so arc isn't clipped
        # Grey background ring
        cv.create_arc(M, M, RW-M, RH-M,
                      start=0, extent=359.9, style='arc',
                      outline=self._tile_bg(), width=RING_W)
        # Amber progress arc  (clockwise from top = start 90, negative extent)
        arc_ext = -(r['score'] / 100 * 359.9)
        gc = self._grade_color(r['grade'])
        cv.create_arc(M, M, RW-M, RH-M,
                      start=90, extent=arc_ext, style='arc',
                      outline=self.AMBER, width=RING_W)
        # Grade letter
        cx, cy = RW // 2, RH // 2
        cv.create_text(cx, cy - 6, text=r['grade'],
                       font=('Segoe UI', 28, 'bold'), fill=gc, anchor='center')
        # Score tiny label under letter
        cv.create_text(cx, cy + 22, text=f"{r['score']}/100",
                       font=('Segoe UI', 8), fill=T['muted'], anchor='center')

        # Score details (right of ring)
        info = tk.Frame(score_row, bg=BG)
        info.pack(side='left', fill='both', expand=True, pady=(4, 0))

        tk.Label(info, text=f"{r['score']} / 100",
                 font=('Segoe UI', 34, 'bold'), bg=BG, fg=T['text']
                 ).pack(anchor='w')

        desc = ('Excellent! All good.'           if r['score'] >= 85 else
                'Good — minor issues detected'   if r['score'] >= 60 else
                'Needs attention!'               if r['score'] >= 40 else
                'Critical — update passwords!')
        tk.Label(info, text=desc, font=FONT_BODY, bg=BG, fg=T['muted']
                 ).pack(anchor='w', pady=(2, 10))

        # Progress bar (amber)
        pb_bg = tk.Frame(info, bg=self._tile_bg(), height=10)
        pb_bg.pack(fill='x', padx=(0, 10))
        tk.Frame(pb_bg, bg=self.AMBER, height=10
                 ).place(relx=0, rely=0, relwidth=r['score']/100, relheight=1)

        # ── 3b. Stat Tiles ─────────────────────────────────────────────────
        tiles_outer = tk.Frame(body, bg=BG)
        tiles_outer.pack(fill='x', pady=(6, 0))
        tiles_outer.columnconfigure((0, 1, 2, 3, 4), weight=1, uniform='stat')

        stat_rows = [
            ('Total',  r['total'],            T['text']),
            ('Strong', r['strong'],           T['strong']),
            ('Fair',   r.get('fair', 0),      T['medium']),
            ('Weak',   len(r['weak']),         T['weak']),
            ('Reused', len(r['reused']),       T['warning']),
        ]
        tile_bg = self._tile_bg()
        for col, (label, val, color) in enumerate(stat_rows):
            cell = tk.Frame(tiles_outer, bg=tile_bg, padx=4, pady=12)
            cell.grid(row=0, column=col, sticky='nsew', padx=4)
            fg = color if val > 0 else T['muted']
            tk.Label(cell, text=str(val), font=('Segoe UI', 20, 'bold'),
                     bg=tile_bg, fg=fg).pack()
            tk.Label(cell, text=label, font=('Segoe UI', 8),
                     bg=tile_bg, fg=T['muted']).pack()

        # ── 3c. Healthy Banner ─────────────────────────────────────────────
        if not r['weak'] and not r['reused']:
            banner_bg = self._banner_bg()
            banner = tk.Frame(body, bg=banner_bg, padx=12, pady=9)
            banner.pack(fill='x', pady=(12, 0))
            tk.Label(banner, text='●', fg=T['strong'],
                     bg=banner_bg, font=('Segoe UI', 11)).pack(side='left', padx=(0, 6))
            tk.Label(banner, text='All passwords look healthy!',
                      font=FONT_BODY_B, bg=banner_bg, fg=T['strong']).pack(side='left')

    def _show_details(self, r):
        """Open a secondary dialog with a full breakdown of issues."""
        T   = self.T
        BG  = T['bg']
        has_issues = r['weak'] or r['reused'] or r['old']

        dlg = tk.Toplevel(self)
        dlg.title('Detailed Report')
        dlg.configure(bg=BG)
        dlg.resizable(False, False)
        dlg.grab_set()

        W, H = 520, 480
        dlg.update_idletasks()
        sw, sh = dlg.winfo_screenwidth(), dlg.winfo_screenheight()
        dlg.geometry(f'{W}x{H}+{(sw-W)//2}+{(sh-H)//2}')

        # Header
        hdr = tk.Frame(dlg, bg=self.NAVY, height=70)
        hdr.pack(fill='x')
        hdr.pack_propagate(False)
        tk.Label(hdr, text='Detailed breakdown',
                 font=('Segoe UI', 13, 'bold'), bg=self.NAVY, fg='#FFFFFF'
                 ).pack(anchor='w', padx=22, pady=(16, 0))
        tk.Label(hdr, text=f"Score {r['score']}/100 · Grade {r['grade']}",
                 font=FONT_SMALL, bg=self.NAVY, fg='#8FA8C8'
                 ).pack(anchor='w', padx=22)

        # Close button (bottom)
        bf = tk.Frame(dlg, bg=BG)
        bf.pack(side='bottom', fill='x', padx=22, pady=14)
        close_f = tk.Frame(bf, bg=T['border'], padx=1, pady=1)
        close_f.pack(side='right')
        tk.Button(close_f, text='Close', command=dlg.destroy,
                  font=FONT_BODY_B, bg=BG, fg=T['text'],
                  relief='flat', bd=0, cursor='hand2',
                  padx=20, pady=8, activebackground=T['bg3']).pack()

        # Scrollable body
        canvas = tk.Canvas(dlg, bg=BG, highlightthickness=0)
        sb = ttk.Scrollbar(dlg, orient='vertical', command=canvas.yview)
        scroll_frame = tk.Frame(canvas, bg=BG)
        scroll_frame.bind('<Configure>',
            lambda e: canvas.configure(scrollregion=canvas.bbox('all')))
        canvas.create_window((0, 0), window=scroll_frame, anchor='nw')
        canvas.configure(yscrollcommand=sb.set)
        canvas.pack(side='left', fill='both', expand=True)
        sb.pack(side='right', fill='y')
        canvas.bind_all('<MouseWheel>',
            lambda e: canvas.yview_scroll(-1*(e.delta//120), 'units'))

        F = scroll_frame
        PAD = {'padx': 22}
        tile_bg = self._tile_bg()

        if not has_issues:
            # All-clear message
            ok_frame = tk.Frame(F, bg=self._banner_bg(), padx=16, pady=14)
            ok_frame.pack(fill='x', padx=22, pady=24)
            tk.Label(ok_frame, text='✓  All passwords look healthy!',
                     font=('Segoe UI', 13, 'bold'),
                     bg=self._banner_bg(), fg=T['strong']).pack(anchor='w')
            tk.Label(ok_frame,
                     text='No weak, reused, or outdated passwords were found.',
                     font=FONT_SMALL, bg=self._banner_bg(), fg=T['muted']
                     ).pack(anchor='w', pady=(4, 0))
            return

        def section(title, items, color, fmt_fn=None):
            if not items:
                return
            # Section heading
            sh_frame = tk.Frame(F, bg=BG)
            sh_frame.pack(fill='x', **PAD, pady=(18, 6))
            indicator = tk.Frame(sh_frame, bg=color, width=4)
            indicator.pack(side='left', fill='y', padx=(0, 8))
            tk.Label(sh_frame, text=title, font=FONT_H3, bg=BG, fg=color
                     ).pack(side='left', anchor='w')
            tk.Label(sh_frame, text=f'({len(items)})', font=FONT_SMALL,
                     bg=BG, fg=T['muted']).pack(side='left', padx=6, anchor='w')
            # Items
            for item in items:
                display = fmt_fn(item) if fmt_fn else str(item)
                row = tk.Frame(F, bg=tile_bg, padx=14, pady=8)
                row.pack(fill='x', padx=22, pady=2)
                tk.Label(row, text='•', font=FONT_BODY, bg=tile_bg,
                         fg=color).pack(side='left', padx=(0, 8))
                tk.Label(row, text=display, font=FONT_BODY, bg=tile_bg,
                         fg=T['text'], wraplength=380, justify='left'
                         ).pack(side='left', anchor='w')

        section('Weak Passwords',    r['weak'],    T['weak'])
        section('Reused Passwords',  r['reused'],  T['warning'])
        section('Old Passwords (> 90 days)', r['old'], T['muted'],
                fmt_fn=lambda o: f"{o['site']}  —  {o['days']} days old")

        # Separator at end
        tk.Frame(F, bg=T['border'], height=1).pack(fill='x', padx=22, pady=16)
