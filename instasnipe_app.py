#!/usr/bin/env python3
"""
InstaSnipe — Application desktop moderne.
pip install customtkinter puis: python3 instasnipe_app.py
"""

import customtkinter as ctk
import threading
import time
import random
import string
import urllib.request
import urllib.error
import http.cookiejar
import ssl
import os

# --- CONFIG ---
DELAY_MIN = 1.5
DELAY_MAX = 3
SAVE_FILE = "resultats.txt"

# --- Names DB ---
PRENOMS_FR_M = ['adam','adrien','alexis','antoine','arthur','axel','baptiste','bastien','benjamin','bryan','cedric','clement','corentin','damien','david','dylan','edouard','enzo','ethan','evan','fabien','florian','gabriel','gauthier','hugo','ivan','jason','jeremy','julien','kevin','killian','leo','liam','logan','loic','louis','lucas','malo','matheo','mathieu','mathis','matteo','maxime','nathan','nicolas','noah','nolan','olivier','oscar','paul','pierre','quentin','rayan','raphael','robin','romain','samuel','simon','sacha','theo','thomas','titouan','valentin','victor','vincent','william','yanis']
PRENOMS_FR_F = ['adele','alice','ambre','amelie','anais','anna','camille','capucine','charlotte','chloe','clara','cloe','coralie','doriane','elena','elisa','elise','elodie','emma','eva','fiona','helene','ines','jade','julie','juliette','laura','lea','lena','lila','lilou','lina','lisa','lola','louise','luna','maeva','manon','margot','marie','marina','marlene','mathilde','mia','noemie','oceane','olivia','pauline','rose','sarah','sofia','valentine','victoire','zoe']
PRENOMS_US_M = ['aaron','alex','andrew','austin','blake','brad','brian','caleb','cameron','chad','chase','chris','cole','connor','corey','dallas','daniel','derek','drew','dylan','eli','ethan','evan','finn','gavin','grant','hunter','isaac','jack','jacob','jake','james','jason','jaxon','jayden','john','jordan','josh','justin','kai','kyle','levi','liam','logan','luke','marcus','mason','matt','max','miles','nathan','nolan','noah','oliver','owen','parker','peter','riley','ryan','sam','scott','seth','shane','steve','tanner','thomas','travis','trevor','troy','tyler','wade','wyatt','zach','zane']
PRENOMS_US_F = ['abby','alexa','alice','amber','anna','aria','ashley','audrey','ava','bella','blair','brooke','carly','casey','chloe','claire','daisy','diana','elena','ellie','emma','faith','grace','hailey','hazel','hope','iris','ivy','jade','jenny','jess','julia','kate','kayla','kelly','kiara','kylie','layla','leah','lily','luna','macy','madison','maria','megan','mia','nadia','naomi','nicole','nora','olivia','paige','quinn','reese','riley','ruby','sarah','savannah','sierra','sofia','stella','taylor','tessa','tiffany','tina','trinity','violet','willow','zoe','zoey']
ALL_PRENOMS = sorted(set(PRENOMS_FR_M + PRENOMS_FR_F + PRENOMS_US_M + PRENOMS_US_F))

V = "aeiouy"
C = "bcdfghjklmnpqrstvwxz"


def rc(s):
    return s[random.randint(0, len(s) - 1)]


def gen_pronounceable(length):
    w = ""
    start_c = random.random() > 0.4
    for i in range(length):
        w += rc(C) if (i % 2 == (0 if start_c else 1)) else rc(V)
    return w


def gen_length_candidates(length, count):
    s = set()
    while len(s) < count:
        u = gen_pronounceable(length) if random.random() < 0.65 else ''.join(random.choice(string.ascii_lowercase) for _ in range(length))
        if len(u) == length:
            s.add(u)
    return list(s)


def gen_name_candidates(names, count):
    result = list(names)
    suffixes = ['_', 'x', 'o', '0', '1', '2', '7', '99']
    prefixes = ['_', 'x', 'its', 'the', 'im']
    for name in names:
        for suf in suffixes:
            result.append(name + suf)
        for pre in prefixes:
            result.append(pre + name)
    random.shuffle(result)
    seen = set()
    final = []
    for u in result:
        u = u.lower()
        if u not in seen and 1 <= len(u) <= 30:
            seen.add(u)
            final.append(u)
    return final[:count]


def gen_keyword_candidates(keyword, count):
    s = set()
    s.add(keyword)
    seps = ['', '_', '.']
    while len(s) < count:
        extra_len = random.randint(1, 5)
        extra = ''.join(random.choice(string.ascii_lowercase + string.digits) for _ in range(extra_len))
        sep = random.choice(seps)
        if random.random() > 0.5:
            s.add(keyword + sep + extra)
        else:
            s.add(extra + sep + keyword)
    return list(s)[:count]


class InstaChecker:
    def __init__(self):
        self.cj = http.cookiejar.CookieJar()
        try:
            self.ctx = ssl.create_default_context()
        except Exception:
            self.ctx = ssl._create_unverified_context()
        self.opener = urllib.request.build_opener(
            urllib.request.HTTPCookieProcessor(self.cj),
            urllib.request.HTTPSHandler(context=self.ctx),
        )
        self.ua = "Mozilla/5.0 (iPhone; CPU iPhone OS 17_6 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.6 Mobile/15E148 Safari/604.1"

    def init_session(self):
        req = urllib.request.Request("https://www.instagram.com/", headers={
            "User-Agent": self.ua,
            "Accept": "text/html",
            "Accept-Language": "fr-FR,fr;q=0.9",
        })
        try:
            resp = self.opener.open(req, timeout=15)
            resp.read()
            return True
        except Exception:
            return False

    def check(self, username):
        url = f"https://www.instagram.com/{username}/"
        req = urllib.request.Request(url, headers={
            "User-Agent": self.ua,
            "Accept": "text/html,application/xhtml+xml",
            "Accept-Language": "fr-FR,fr;q=0.9",
            "Referer": "https://www.instagram.com/",
        })
        try:
            resp = self.opener.open(req, timeout=15)
            body = resp.read(15000).decode("utf-8", errors="ignore")
            if "Page Not Found" in body or "this page isn" in body.lower() or "may have been removed" in body.lower():
                return "dispo"
            return "pris"
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return "dispo"
            elif e.code == 429:
                return "429"
            return f"err_{e.code}"
        except Exception:
            return "err"


# --- THEME ---
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("dark-blue")

FONT = "Segoe UI"
BG = "#08080e"
CARD = "#101020"
CARD2 = "#161630"
INPUT = "#0c0c18"
BORDER = "#1c1c36"
TEXT = "#e8e8f2"
TEXT2 = "#9494b4"
TEXT3 = "#505074"
ACCENT = "#7c5cf5"
ACCENT_H = "#6a4ae0"
GREEN = "#2dd4a0"
RED = "#ef5050"
ORANGE = "#f0a040"


class StatCard(ctk.CTkFrame):
    def __init__(self, master, label, color, **kw):
        super().__init__(master, fg_color=CARD, corner_radius=16,
                         border_width=1, border_color=BORDER, **kw)
        self.val = ctk.CTkLabel(self, text="0", font=(FONT, 28, "bold"), text_color=color)
        self.val.pack(pady=(16, 2))
        ctk.CTkLabel(self, text=label, font=(FONT, 11), text_color=TEXT3).pack(pady=(0, 14))

    def set(self, v):
        self.val.configure(text=str(v))


class InstaSnipeApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("InstaSnipe")
        self.geometry("560x820")
        self.minsize(460, 640)
        self.configure(fg_color=BG)
        self.scanning = False
        self.checker = InstaChecker()
        self.stats = {"checked": 0, "found": 0, "rl": 0}
        self.current_filter = "length"
        self.scan_start = 0
        self.total_candidates = 0
        self._build()

    def _build(self):
        c = ctk.CTkScrollableFrame(self, fg_color=BG, corner_radius=0,
                                   scrollbar_button_color=BORDER,
                                   scrollbar_button_hover_color=TEXT3)
        c.pack(fill="both", expand=True, padx=20, pady=10)

        # Header
        hdr = ctk.CTkFrame(c, fg_color="transparent")
        hdr.pack(fill="x", pady=(10, 4))
        row = ctk.CTkFrame(hdr, fg_color="transparent")
        row.pack()
        ctk.CTkLabel(row, text="Insta", font=(FONT, 34, "bold"), text_color=TEXT).pack(side="left")
        ctk.CTkLabel(row, text="Snipe", font=(FONT, 34, "bold"), text_color=ACCENT).pack(side="left")
        ctk.CTkLabel(hdr, text="Trouve des pseudos Instagram disponibles",
                     font=(FONT, 12), text_color=TEXT3).pack(pady=(2, 0))

        ctk.CTkFrame(c, fg_color=BORDER, height=1, corner_radius=0).pack(fill="x", pady=12)

        # Filter card
        fc = ctk.CTkFrame(c, fg_color=CARD, corner_radius=18, border_width=1, border_color=BORDER)
        fc.pack(fill="x", pady=(0, 10))

        ctk.CTkLabel(fc, text="FILTRE", font=(FONT, 11, "bold"),
                     text_color=TEXT3).pack(anchor="w", padx=20, pady=(16, 8))

        # Filter tabs
        tabs = ctk.CTkFrame(fc, fg_color="transparent")
        tabs.pack(fill="x", padx=16, pady=(0, 12))
        tabs.grid_columnconfigure((0, 1, 2, 3), weight=1)

        self.f_btns = {}
        for i, (txt, key) in enumerate([("4L / 5L", "length"), ("Prenom", "name"),
                                         ("Mot-cle", "keyword"), ("Exact", "custom")]):
            btn = ctk.CTkButton(tabs, text=txt, font=(FONT, 12, "bold"), height=38,
                                corner_radius=12, border_width=1,
                                border_color=ACCENT if key == "length" else BORDER,
                                fg_color=ACCENT if key == "length" else "transparent",
                                hover_color=ACCENT_H,
                                text_color="white" if key == "length" else TEXT2,
                                command=lambda k=key: self._set_filter(k))
            btn.grid(row=0, column=i, padx=3, sticky="ew")
            self.f_btns[key] = btn

        # Options container
        self.opt = ctk.CTkFrame(fc, fg_color="transparent")
        self.opt.pack(fill="x", padx=20, pady=(0, 14))

        # Length
        self.f_len = ctk.CTkFrame(self.opt, fg_color="transparent")
        ctk.CTkLabel(self.f_len, text="Longueur du pseudo",
                     font=(FONT, 13), text_color=TEXT2).pack(anchor="w", pady=(0, 8))
        lr = ctk.CTkFrame(self.f_len, fg_color="transparent")
        lr.pack(fill="x")
        self.length_var = ctk.IntVar(value=4)
        self.l_btns = []
        for n in [3, 4, 5, 6, 7]:
            b = ctk.CTkButton(lr, text=f"{n}L", width=58, height=42,
                              font=("Courier", 15, "bold"), corner_radius=12,
                              border_width=1, border_color=BORDER,
                              fg_color=ACCENT if n == 4 else INPUT,
                              hover_color=ACCENT_H,
                              text_color="white" if n == 4 else TEXT2,
                              command=lambda v=n: self._pick_len(v))
            b.pack(side="left", padx=3)
            self.l_btns.append((n, b))

        # Name
        self.f_name = ctk.CTkFrame(self.opt, fg_color="transparent")
        ctk.CTkLabel(self.f_name, text="Prenoms (virgule) ou vide = tous",
                     font=(FONT, 13), text_color=TEXT2).pack(anchor="w", pady=(0, 8))
        self.name_e = ctk.CTkEntry(self.f_name, height=44, corner_radius=12,
                                   font=(FONT, 13), fg_color=INPUT,
                                   border_color=BORDER, border_width=1, text_color=TEXT,
                                   placeholder_text="ex: lola, hugo, emma",
                                   placeholder_text_color=TEXT3)
        self.name_e.pack(fill="x")

        # Keyword
        self.f_kw = ctk.CTkFrame(self.opt, fg_color="transparent")
        ctk.CTkLabel(self.f_kw, text="Mot-cle a inclure",
                     font=(FONT, 13), text_color=TEXT2).pack(anchor="w", pady=(0, 8))
        self.kw_e = ctk.CTkEntry(self.f_kw, height=44, corner_radius=12,
                                 font=(FONT, 13), fg_color=INPUT,
                                 border_color=BORDER, border_width=1, text_color=TEXT,
                                 placeholder_text="ex: dark, fire, zx",
                                 placeholder_text_color=TEXT3)
        self.kw_e.pack(fill="x")

        # Custom
        self.f_cust = ctk.CTkFrame(self.opt, fg_color="transparent")
        ctk.CTkLabel(self.f_cust, text="Pseudos exacts (un par ligne)",
                     font=(FONT, 13), text_color=TEXT2).pack(anchor="w", pady=(0, 8))
        self.cust_t = ctk.CTkTextbox(self.f_cust, height=100, corner_radius=12,
                                     font=(FONT, 13), fg_color=INPUT,
                                     border_color=BORDER, border_width=1, text_color=TEXT)
        self.cust_t.pack(fill="x")

        self.f_len.pack(fill="x")

        # Batch
        bf = ctk.CTkFrame(fc, fg_color=INPUT, corner_radius=12,
                          border_width=1, border_color=BORDER)
        bf.pack(fill="x", padx=20, pady=(0, 16))
        bi = ctk.CTkFrame(bf, fg_color="transparent")
        bi.pack(fill="x", padx=14, pady=10)
        ctk.CTkLabel(bi, text="Nombre a scanner", font=(FONT, 13), text_color=TEXT2).pack(side="left")
        self.batch_var = ctk.StringVar(value="1 000")
        ctk.CTkOptionMenu(bi, values=["100", "500", "1 000", "5 000", "10 000", "100 000"],
                          variable=self.batch_var, width=120, height=34, corner_radius=10,
                          font=(FONT, 12, "bold"), fg_color=CARD2, button_color=ACCENT,
                          button_hover_color=ACCENT_H, dropdown_fg_color=CARD,
                          dropdown_hover_color=ACCENT, text_color=TEXT).pack(side="right")

        # Start
        self.start_btn = ctk.CTkButton(c, text="LANCER LE SCAN",
                                       font=(FONT, 15, "bold"), height=54, corner_radius=14,
                                       fg_color=ACCENT, hover_color=ACCENT_H, text_color="white",
                                       command=self._toggle)
        self.start_btn.pack(fill="x", pady=(4, 12))

        # Progress bar
        self.prog_frame = ctk.CTkFrame(c, fg_color=CARD, corner_radius=14,
                                       border_width=1, border_color=BORDER)
        self.prog_frame.pack(fill="x", pady=(0, 10))
        pf_inner = ctk.CTkFrame(self.prog_frame, fg_color="transparent")
        pf_inner.pack(fill="x", padx=16, pady=12)
        self.prog_pct = ctk.CTkLabel(pf_inner, text="0%", font=(FONT, 12, "bold"), text_color=ACCENT)
        self.prog_pct.pack(anchor="e")
        self.prog_bar = ctk.CTkProgressBar(pf_inner, height=8, corner_radius=4,
                                           fg_color=INPUT, progress_color=ACCENT,
                                           border_width=0)
        self.prog_bar.pack(fill="x", pady=(4, 0))
        self.prog_bar.set(0)
        self.speed_lbl = ctk.CTkLabel(pf_inner, text="0 pseudos/min — temps: 0:00",
                                      font=(FONT, 10), text_color=TEXT3)
        self.speed_lbl.pack(anchor="w", pady=(6, 0))

        # Stats
        sr = ctk.CTkFrame(c, fg_color="transparent")
        sr.pack(fill="x", pady=(0, 10))
        sr.grid_columnconfigure((0, 1, 2), weight=1)
        self.s_chk = StatCard(sr, "Scannes", TEXT)
        self.s_chk.grid(row=0, column=0, padx=4, sticky="ew")
        self.s_ok = StatCard(sr, "Disponibles", GREEN)
        self.s_ok.grid(row=0, column=1, padx=4, sticky="ew")
        self.s_rl = StatCard(sr, "Rate limit", ORANGE)
        self.s_rl.grid(row=0, column=2, padx=4, sticky="ew")

        # Current
        cf = ctk.CTkFrame(c, fg_color=CARD, corner_radius=14, border_width=1, border_color=BORDER)
        cf.pack(fill="x", pady=(0, 10))
        ctk.CTkLabel(cf, text="EN COURS", font=(FONT, 10, "bold"), text_color=TEXT3).pack(pady=(10, 2))
        self.cur = ctk.CTkLabel(cf, text="@____", font=("Courier", 22, "bold"), text_color=ACCENT)
        self.cur.pack(pady=(0, 12))

        # Log
        lf = ctk.CTkFrame(c, fg_color=CARD, corner_radius=18, border_width=1, border_color=BORDER)
        lf.pack(fill="both", expand=True, pady=(0, 10))
        ctk.CTkLabel(lf, text="RESULTATS", font=(FONT, 11, "bold"),
                     text_color=TEXT3).pack(anchor="w", padx=20, pady=(14, 6))
        self.log = ctk.CTkTextbox(lf, height=200, corner_radius=12,
                                  font=("Courier", 11), fg_color=INPUT,
                                  border_color=BORDER, border_width=1,
                                  text_color=TEXT2, state="disabled")
        self.log.pack(fill="both", expand=True, padx=14, pady=(0, 14))
        self.log._textbox.tag_config("green", foreground=GREEN)
        self.log._textbox.tag_config("orange", foreground=ORANGE)
        self.log._textbox.tag_config("dim", foreground=TEXT3)

        # Bottom buttons
        bot = ctk.CTkFrame(c, fg_color="transparent")
        bot.pack(fill="x", pady=(0, 8))
        bot.grid_columnconfigure((0, 1), weight=1)

        self.copy_btn = ctk.CTkButton(bot, text="Copier les resultats",
                                      font=(FONT, 12), height=38, corner_radius=12,
                                      fg_color=CARD2, hover_color=BORDER,
                                      border_width=1, border_color=BORDER,
                                      text_color=TEXT2, command=self._copy)
        self.copy_btn.grid(row=0, column=0, padx=4, sticky="ew")

        self.open_btn = ctk.CTkButton(bot, text="Ouvrir resultats.txt",
                                      font=(FONT, 12), height=38, corner_radius=12,
                                      fg_color=CARD2, hover_color=BORDER,
                                      border_width=1, border_color=BORDER,
                                      text_color=TEXT2, command=self._open_file)
        self.open_btn.grid(row=0, column=1, padx=4, sticky="ew")

        ctk.CTkLabel(c, text="Double verification — les pseudos sont confirmes 2x",
                     font=(FONT, 10), text_color=TEXT3).pack(pady=(4, 8))

    def _beep(self):
        try:
            self.bell()
        except Exception:
            pass

    def _copy(self):
        try:
            with open(SAVE_FILE, "r") as f:
                data = f.read().strip()
            if data:
                self.clipboard_clear()
                self.clipboard_append(data)
                self.copy_btn.configure(text="Copie !", text_color=GREEN)
                self.after(2000, lambda: self.copy_btn.configure(
                    text="Copier les resultats", text_color=TEXT2))
            else:
                self.copy_btn.configure(text="Aucun resultat", text_color=ORANGE)
                self.after(2000, lambda: self.copy_btn.configure(
                    text="Copier les resultats", text_color=TEXT2))
        except FileNotFoundError:
            self.copy_btn.configure(text="Aucun resultat", text_color=ORANGE)
            self.after(2000, lambda: self.copy_btn.configure(
                text="Copier les resultats", text_color=TEXT2))

    def _open_file(self):
        import subprocess
        try:
            subprocess.Popen(["xdg-open", SAVE_FILE])
        except Exception:
            self._log(f"Ouvre manuellement: {os.path.abspath(SAVE_FILE)}", "dim")

    def _set_filter(self, k):
        self.current_filter = k
        for key, btn in self.f_btns.items():
            if key == k:
                btn.configure(fg_color=ACCENT, border_color=ACCENT, text_color="white")
            else:
                btn.configure(fg_color="transparent", border_color=BORDER, text_color=TEXT2)
        for f in [self.f_len, self.f_name, self.f_kw, self.f_cust]:
            f.pack_forget()
        {"length": self.f_len, "name": self.f_name,
         "keyword": self.f_kw, "custom": self.f_cust}[k].pack(fill="x")

    def _pick_len(self, v):
        self.length_var.set(v)
        for n, b in self.l_btns:
            b.configure(fg_color=ACCENT if n == v else INPUT,
                        text_color="white" if n == v else TEXT2)

    def _log(self, msg, tag=None):
        self.log.configure(state="normal")
        if tag:
            self.log._textbox.insert("end", msg + "\n", tag)
        else:
            self.log.insert("end", msg + "\n")
        self.log.see("end")
        self.log.configure(state="disabled")

    def _upd(self):
        self.s_chk.set(self.stats["checked"])
        self.s_ok.set(self.stats["found"])
        self.s_rl.set(self.stats["rl"])
        if self.total_candidates > 0:
            pct = self.stats["checked"] / self.total_candidates
            self.prog_bar.set(pct)
            self.prog_pct.configure(text=f"{int(pct * 100)}%")
        elapsed = time.time() - self.scan_start if self.scan_start else 0
        mins = int(elapsed) // 60
        secs = int(elapsed) % 60
        speed = int(self.stats["checked"] / (elapsed / 60)) if elapsed > 5 else 0
        self.speed_lbl.configure(text=f"{speed} pseudos/min — temps: {mins}:{secs:02d}")

    def _toggle(self):
        if self.scanning:
            self.scanning = False
            self.start_btn.configure(text="LANCER LE SCAN", fg_color=ACCENT, hover_color=ACCENT_H)
        else:
            self.scanning = True
            self.start_btn.configure(text="ARRETER LE SCAN", fg_color=RED, hover_color="#c03030")
            self.stats = {"checked": 0, "found": 0, "rl": 0}
            self._upd()
            self.log.configure(state="normal")
            self.log.delete("1.0", "end")
            self.log.configure(state="disabled")
            threading.Thread(target=self._scan, daemon=True).start()

    def _gen(self):
        count = int(self.batch_var.get().replace(" ", ""))
        if self.current_filter == "length":
            return gen_length_candidates(self.length_var.get(), count)
        elif self.current_filter == "name":
            raw = self.name_e.get().strip()
            names = [n.strip().lower() for n in raw.split(",") if n.strip()] if raw else ALL_PRENOMS
            return gen_name_candidates(names, count)
        elif self.current_filter == "keyword":
            kw = self.kw_e.get().strip().lower().replace(" ", "") or "user"
            return gen_keyword_candidates(kw, count)
        elif self.current_filter == "custom":
            raw = self.cust_t.get("1.0", "end").strip()
            return [l.strip().replace("@", "").lower() for l in raw.split("\n") if l.strip()]
        return []

    def _scan(self):
        self.after(0, lambda: self._log("Initialisation...", "dim"))
        self.checker.init_session()
        time.sleep(1)
        cands = self._gen()
        self.total_candidates = len(cands)
        self.scan_start = time.time()
        self.after(0, lambda: self._log(f"{len(cands)} pseudos a tester", "dim"))
        self.after(0, lambda: self._log(""))
        c429 = 0
        cur_delay_min = DELAY_MIN
        cur_delay_max = DELAY_MAX
        last_20 = []
        for u in cands:
            if not self.scanning:
                break
            if c429 >= 5:
                self.after(0, lambda: self._log("Trop de 429 — pause 30s...", "orange"))
                for _ in range(30):
                    if not self.scanning:
                        break
                    time.sleep(1)
                c429 = 0
                cur_delay_min = min(cur_delay_min + 1, 8)
                cur_delay_max = min(cur_delay_max + 1, 12)
                self.after(0, lambda mn=cur_delay_min, mx=cur_delay_max:
                           self._log(f"  Delai ajuste: {mn:.1f}-{mx:.1f}s", "dim"))
            self.after(0, lambda u=u: self.cur.configure(text=f"@{u}"))
            r = self.checker.check(u)
            self.stats["checked"] += 1
            last_20.append(r)
            if len(last_20) > 20:
                last_20.pop(0)
            if len(last_20) == 20:
                rate = last_20.count("429") / 20
                if rate < 0.1 and cur_delay_min > DELAY_MIN:
                    cur_delay_min = max(DELAY_MIN, cur_delay_min - 0.5)
                    cur_delay_max = max(DELAY_MAX, cur_delay_max - 0.5)
            if r == "dispo":
                self.after(0, lambda u=u: self._log(f"  @{u} — potentiel...", "dim"))
                time.sleep(random.uniform(1.5, 2.5))
                r2 = self.checker.check(u)
                if r2 == "dispo":
                    self.stats["found"] += 1
                    c429 = 0
                    self.after(0, lambda u=u: self._log(f"  @{u} — CONFIRME DISPONIBLE", "green"))
                    self.after(0, self._beep)
                    try:
                        with open(SAVE_FILE, "a") as f:
                            f.write(f"@{u}  https://www.instagram.com/{u}/\n")
                    except Exception:
                        pass
                else:
                    c429 = 0
                    self.after(0, lambda u=u: self._log(f"  @{u} — faux positif", "dim"))
            elif r == "pris":
                c429 = 0
                self.after(0, lambda u=u: self._log(f"  @{u} — pris", "dim"))
            elif r == "429":
                self.stats["rl"] += 1
                c429 += 1
                self.after(0, lambda u=u: self._log(f"  @{u} — rate limit", "orange"))
            else:
                self.after(0, lambda u=u, r=r: self._log(f"  @{u} — {r}"))
            self.after(0, self._upd)
            d = random.uniform(cur_delay_min, cur_delay_max)
            t0 = time.time()
            while time.time() - t0 < d:
                if not self.scanning:
                    break
                time.sleep(0.2)
        self.scanning = False
        self.after(0, lambda: self.start_btn.configure(text="LANCER LE SCAN",
                                                        fg_color=ACCENT, hover_color=ACCENT_H))
        self.after(0, lambda: self.cur.configure(text="@____"))
        self.after(0, lambda: self.prog_bar.set(1.0))
        self.after(0, lambda: self.prog_pct.configure(text="100%"))
        elapsed = time.time() - self.scan_start if self.scan_start else 0
        mins = int(elapsed) // 60
        secs = int(elapsed) % 60
        n = self.stats["found"]
        self.after(0, lambda: self._log(f"\nTermine en {mins}:{secs:02d} — {n} pseudo(s) disponible(s)", "dim"))
        if n:
            self.after(0, lambda: self._log(f"Sauvegardes dans {SAVE_FILE}", "green"))


if __name__ == "__main__":
    app = InstaSnipeApp()
    app.mainloop()
