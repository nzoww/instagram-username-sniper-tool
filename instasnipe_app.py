#!/usr/bin/env python3
"""
InstaSnipe — Application desktop.
Lance: python3 instasnipe_app.py
"""

import tkinter as tk
from tkinter import ttk, scrolledtext
import urllib.request
import urllib.error
import http.cookiejar
import threading
import time
import random
import string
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


# --- COLORS ---
BG = "#0a0a0f"
BG_CARD = "#131320"
BG_INPUT = "#0e0e18"
TEXT = "#e4e4ee"
TEXT2 = "#8484a0"
TEXT3 = "#4e4e68"
ACCENT = "#7c6bf0"
GREEN = "#34d399"
RED = "#f87171"
ORANGE = "#fb923c"


class InstaSnipeApp:
    def __init__(self, root):
        self.root = root
        self.root.title("InstaSnipe")
        self.root.configure(bg=BG)
        self.root.geometry("520x720")
        self.root.minsize(420, 600)

        self.scanning = False
        self.checker = InstaChecker()
        self.stats = {"checked": 0, "found": 0, "rate_limited": 0}

        self.build_ui()

    def build_ui(self):
        # Main scrollable frame
        main = tk.Frame(self.root, bg=BG)
        main.pack(fill="both", expand=True, padx=16, pady=8)

        # Header
        hdr = tk.Frame(main, bg=BG)
        hdr.pack(fill="x", pady=(8, 12))
        title = tk.Label(hdr, text="InstaSnipe", font=("Helvetica", 26, "bold"), fg=ACCENT, bg=BG)
        title.pack()
        sub = tk.Label(hdr, text="username scanner", font=("Courier", 10), fg=TEXT3, bg=BG)
        sub.pack()

        # --- Filter section ---
        f_frame = tk.LabelFrame(main, text="  FILTRE  ", font=("Helvetica", 9, "bold"), fg=TEXT3, bg=BG_CARD,
                                bd=1, relief="solid", highlightbackground="#1e1e2e", highlightthickness=1,
                                padx=12, pady=10)
        f_frame.pack(fill="x", pady=(0, 8))

        # Filter type
        self.filter_var = tk.StringVar(value="length")
        btn_row = tk.Frame(f_frame, bg=BG_CARD)
        btn_row.pack(fill="x", pady=(0, 10))

        filters = [("4L / 5L / 6L", "length"), ("Prenom", "name"), ("Mot-cle", "keyword"), ("Exact", "custom")]
        for text, val in filters:
            rb = tk.Radiobutton(btn_row, text=text, variable=self.filter_var, value=val,
                                font=("Helvetica", 10, "bold"), fg=TEXT2, bg=BG_CARD,
                                selectcolor=BG_INPUT, activebackground=BG_CARD, activeforeground=ACCENT,
                                indicatoron=0, bd=0, padx=12, pady=6, relief="flat",
                                command=self.on_filter_change)
            rb.pack(side="left", padx=2)

        # Filter options frame
        self.opt_frame = tk.Frame(f_frame, bg=BG_CARD)
        self.opt_frame.pack(fill="x")

        # Length options
        self.length_frame = tk.Frame(self.opt_frame, bg=BG_CARD)
        tk.Label(self.length_frame, text="Longueur :", font=("Helvetica", 11), fg=TEXT2, bg=BG_CARD).pack(side="left")
        self.length_var = tk.IntVar(value=4)
        for n in [3, 4, 5, 6, 7]:
            rb = tk.Radiobutton(self.length_frame, text=f"{n}L", variable=self.length_var, value=n,
                                font=("Courier", 12, "bold"), fg=TEXT2, bg=BG_CARD,
                                selectcolor=ACCENT, activebackground=BG_CARD, activeforeground=TEXT,
                                indicatoron=0, bd=1, padx=10, pady=4, relief="solid")
            rb.pack(side="left", padx=3)
        self.length_frame.pack(fill="x", pady=4)

        # Name options
        self.name_frame = tk.Frame(self.opt_frame, bg=BG_CARD)
        tk.Label(self.name_frame, text="Prenoms (virgule) ou vide = tous :", font=("Helvetica", 10), fg=TEXT2, bg=BG_CARD).pack(anchor="w")
        self.name_entry = tk.Entry(self.name_frame, font=("Courier", 12), bg=BG_INPUT, fg=TEXT,
                                   insertbackground=TEXT, bd=0, relief="flat", highlightthickness=1,
                                   highlightbackground="#1e1e2e", highlightcolor=ACCENT)
        self.name_entry.pack(fill="x", pady=4, ipady=4)

        # Keyword options
        self.kw_frame = tk.Frame(self.opt_frame, bg=BG_CARD)
        tk.Label(self.kw_frame, text="Mot-cle :", font=("Helvetica", 10), fg=TEXT2, bg=BG_CARD).pack(anchor="w")
        self.kw_entry = tk.Entry(self.kw_frame, font=("Courier", 12), bg=BG_INPUT, fg=TEXT,
                                 insertbackground=TEXT, bd=0, relief="flat", highlightthickness=1,
                                 highlightbackground="#1e1e2e", highlightcolor=ACCENT)
        self.kw_entry.pack(fill="x", pady=4, ipady=4)

        # Custom options
        self.custom_frame = tk.Frame(self.opt_frame, bg=BG_CARD)
        tk.Label(self.custom_frame, text="Pseudos (un par ligne) :", font=("Helvetica", 10), fg=TEXT2, bg=BG_CARD).pack(anchor="w")
        self.custom_text = tk.Text(self.custom_frame, font=("Courier", 11), bg=BG_INPUT, fg=TEXT,
                                   insertbackground=TEXT, bd=0, relief="flat", height=4,
                                   highlightthickness=1, highlightbackground="#1e1e2e", highlightcolor=ACCENT)
        self.custom_text.pack(fill="x", pady=4)

        # Batch size
        batch_row = tk.Frame(f_frame, bg=BG_CARD)
        batch_row.pack(fill="x", pady=(8, 0))
        tk.Label(batch_row, text="Nombre a tester :", font=("Helvetica", 10), fg=TEXT2, bg=BG_CARD).pack(side="left")
        self.batch_var = tk.StringVar(value="1000")
        batch_menu = tk.OptionMenu(batch_row, self.batch_var, "100", "500", "1000", "5000", "10000", "100000")
        batch_menu.config(font=("Courier", 10), bg=BG_INPUT, fg=TEXT, bd=0, highlightthickness=0,
                          activebackground=ACCENT, activeforeground=TEXT)
        batch_menu["menu"].config(bg=BG_INPUT, fg=TEXT, font=("Courier", 10))
        batch_menu.pack(side="left", padx=8)

        self.on_filter_change()

        # --- Start button ---
        self.start_btn = tk.Button(main, text="LANCER LE SCAN", font=("Helvetica", 13, "bold"),
                                   fg="white", bg=ACCENT, activebackground="#6a5ad4", activeforeground="white",
                                   bd=0, relief="flat", cursor="hand2", pady=10,
                                   command=self.toggle_scan)
        self.start_btn.pack(fill="x", pady=(4, 8))

        # --- Stats ---
        stats_frame = tk.Frame(main, bg=BG_CARD, highlightbackground="#1e1e2e", highlightthickness=1)
        stats_frame.pack(fill="x", pady=(0, 8))

        self.stat_labels = {}
        stats_row = tk.Frame(stats_frame, bg=BG_CARD)
        stats_row.pack(fill="x", padx=12, pady=10)
        for i, (key, label, color) in enumerate([("checked", "Scannes", TEXT), ("found", "Dispos", GREEN), ("rate_limited", "429", ORANGE)]):
            col = tk.Frame(stats_row, bg=BG_CARD)
            col.pack(side="left", expand=True)
            val_lbl = tk.Label(col, text="0", font=("Courier", 18, "bold"), fg=color, bg=BG_CARD)
            val_lbl.pack()
            tk.Label(col, text=label, font=("Helvetica", 9), fg=TEXT3, bg=BG_CARD).pack()
            self.stat_labels[key] = val_lbl

        # --- Current username ---
        self.current_lbl = tk.Label(main, text="@____", font=("Courier", 16, "bold"), fg=ACCENT, bg=BG,
                                    anchor="center")
        self.current_lbl.pack(fill="x", pady=(0, 4))

        # --- Log ---
        log_frame = tk.LabelFrame(main, text="  RESULTATS  ", font=("Helvetica", 9, "bold"), fg=TEXT3, bg=BG_CARD,
                                  bd=1, relief="solid", highlightbackground="#1e1e2e", highlightthickness=1,
                                  padx=8, pady=6)
        log_frame.pack(fill="both", expand=True, pady=(0, 8))

        self.log = scrolledtext.ScrolledText(log_frame, font=("Courier", 10), bg=BG_INPUT, fg=TEXT2,
                                             insertbackground=TEXT, bd=0, relief="flat", height=12, state="disabled",
                                             highlightthickness=0)
        self.log.pack(fill="both", expand=True)
        self.log.tag_config("green", foreground=GREEN)
        self.log.tag_config("red", foreground=RED)
        self.log.tag_config("orange", foreground=ORANGE)
        self.log.tag_config("info", foreground=TEXT3)

    def on_filter_change(self):
        for w in [self.length_frame, self.name_frame, self.kw_frame, self.custom_frame]:
            w.pack_forget()
        f = self.filter_var.get()
        if f == "length":
            self.length_frame.pack(fill="x", pady=4)
        elif f == "name":
            self.name_frame.pack(fill="x", pady=4)
        elif f == "keyword":
            self.kw_frame.pack(fill="x", pady=4)
        elif f == "custom":
            self.custom_frame.pack(fill="x", pady=4)

    def log_msg(self, msg, tag=None):
        self.log.config(state="normal")
        if tag:
            self.log.insert("end", msg + "\n", tag)
        else:
            self.log.insert("end", msg + "\n")
        self.log.see("end")
        self.log.config(state="disabled")

    def update_stats(self):
        for key, lbl in self.stat_labels.items():
            lbl.config(text=str(self.stats[key]))

    def toggle_scan(self):
        if self.scanning:
            self.scanning = False
            self.start_btn.config(text="LANCER LE SCAN", bg=ACCENT)
        else:
            self.scanning = True
            self.start_btn.config(text="ARRETER", bg=RED)
            self.stats = {"checked": 0, "found": 0, "rate_limited": 0}
            self.update_stats()
            t = threading.Thread(target=self.scan_thread, daemon=True)
            t.start()

    def generate_candidates(self):
        f = self.filter_var.get()
        count = int(self.batch_var.get())
        if f == "length":
            return gen_length_candidates(self.length_var.get(), count)
        elif f == "name":
            raw = self.name_entry.get().strip()
            names = [n.strip().lower() for n in raw.split(",") if n.strip()] if raw else ALL_PRENOMS
            return gen_name_candidates(names, count)
        elif f == "keyword":
            kw = self.kw_entry.get().strip().lower().replace(" ", "") or "user"
            return gen_keyword_candidates(kw, count)
        elif f == "custom":
            raw = self.custom_text.get("1.0", "end").strip()
            return [l.strip().replace("@", "").lower() for l in raw.split("\n") if l.strip()]
        return []

    def scan_thread(self):
        self.root.after(0, lambda: self.log_msg("[*] Initialisation session Instagram...", "info"))
        self.checker.init_session()
        time.sleep(1)

        candidates = self.generate_candidates()
        self.root.after(0, lambda: self.log_msg(f"[*] {len(candidates)} pseudos a verifier", "info"))
        self.root.after(0, lambda: self.log_msg(f"[*] Resultats sauvegardes dans {SAVE_FILE}", "info"))
        self.root.after(0, lambda: self.log_msg("", "info"))

        consecutive_429 = 0

        for username in candidates:
            if not self.scanning:
                break

            if consecutive_429 >= 5:
                self.root.after(0, lambda: self.log_msg("[!] Trop de 429 — pause 30s...", "orange"))
                for _ in range(30):
                    if not self.scanning:
                        break
                    time.sleep(1)
                consecutive_429 = 0

            self.root.after(0, lambda u=username: self.current_lbl.config(text=f"@{u}"))
            result = self.checker.check(username)
            self.stats["checked"] += 1

            if result == "dispo":
                self.stats["found"] += 1
                consecutive_429 = 0
                self.root.after(0, lambda u=username: self.log_msg(f"  >>> @{u} — DISPONIBLE <<<", "green"))
                try:
                    with open(SAVE_FILE, "a") as f:
                        f.write(f"@{username}  https://www.instagram.com/{username}/\n")
                except Exception:
                    pass
            elif result == "pris":
                consecutive_429 = 0
                self.root.after(0, lambda u=username: self.log_msg(f"  [ ] @{u} — pris"))
            elif result == "429":
                self.stats["rate_limited"] += 1
                consecutive_429 += 1
                self.root.after(0, lambda u=username: self.log_msg(f"  [!] @{u} — 429", "orange"))
            else:
                self.root.after(0, lambda u=username, r=result: self.log_msg(f"  [?] @{u} — {r}"))

            self.root.after(0, self.update_stats)

            delay = random.uniform(DELAY_MIN, DELAY_MAX)
            t0 = time.time()
            while time.time() - t0 < delay:
                if not self.scanning:
                    break
                time.sleep(0.2)

        self.scanning = False
        self.root.after(0, lambda: self.start_btn.config(text="LANCER LE SCAN", bg=ACCENT))
        self.root.after(0, lambda: self.current_lbl.config(text="@____"))
        found = self.stats['found']
        self.root.after(0, lambda: self.log_msg(f"\n[*] Termine — {found} pseudo(s) dispo(s) trouve(s)", "info"))
        if found > 0:
            self.root.after(0, lambda: self.log_msg(f"[*] Resultats dans: {SAVE_FILE}", "green"))


if __name__ == "__main__":
    root = tk.Tk()
    app = InstaSnipeApp(root)
    root.mainloop()
