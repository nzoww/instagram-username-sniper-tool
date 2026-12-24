#!/usr/bin/env python3
"""
InstaSnipe — Trouve des pseudos Instagram disponibles.
Lance: python3 instasnipe.py

Filtres disponibles (choisis au lancement):
  1. Longueur (4L, 5L, etc.)
  2. Prenom (lola, matheo, emma...)
  3. Mot-cle (wolf, dark, zen...)
  4. Liste perso (tes pseudos a verifier)
"""

import urllib.request
import urllib.error
import http.cookiejar
import time
import random
import string
import ssl
import sys
import os

# --- CONFIG ---
DELAY_MIN = 1.5    # secondes min entre requetes
DELAY_MAX = 3      # secondes max entre requetes
MAX_RESULTS = 999999  # quasi illimite — s'arrete que si tu fais Ctrl+C
BATCH_SIZE = 100000   # nombre de pseudos a tester par batch

# --- Prenoms ---
PRENOMS_FR_M = ['adam','adrien','alexis','antoine','arthur','axel','baptiste','bastien','benjamin','bryan','cedric','clement','corentin','damien','david','dylan','edouard','enzo','ethan','evan','fabien','florian','gabriel','gauthier','hugo','ivan','jason','jeremy','julien','kevin','killian','leo','liam','logan','loic','louis','lucas','malo','matheo','mathieu','mathis','matteo','maxime','nathan','nicolas','noah','nolan','olivier','oscar','paul','pierre','quentin','rayan','raphael','robin','romain','samuel','simon','sacha','theo','thomas','titouan','valentin','victor','vincent','william','yanis']
PRENOMS_FR_F = ['adele','alice','ambre','amelie','anais','anna','camille','capucine','charlotte','chloe','clara','cloe','coralie','doriane','elena','elisa','elise','elodie','emma','eva','fiona','helene','ines','jade','julie','juliette','laura','lea','lena','lila','lilou','lina','lisa','lola','louise','luna','maeva','manon','margot','marie','marina','marlene','mathilde','mia','noemie','oceane','olivia','pauline','rose','sarah','sofia','valentine','victoire','zoe']
PRENOMS_US_M = ['aaron','alex','andrew','austin','blake','brad','brian','caleb','cameron','chad','chase','chris','cole','connor','corey','dallas','daniel','derek','drew','dylan','eli','ethan','evan','finn','gavin','grant','hunter','isaac','jack','jacob','jake','james','jason','jaxon','jayden','john','jordan','josh','justin','kai','kyle','levi','liam','logan','luke','marcus','mason','matt','max','miles','nathan','nolan','noah','oliver','owen','parker','peter','riley','ryan','sam','scott','seth','shane','steve','tanner','thomas','travis','trevor','troy','tyler','wade','wyatt','zach','zane']
PRENOMS_US_F = ['abby','alexa','alice','amber','anna','aria','ashley','audrey','ava','bella','blair','brooke','carly','casey','chloe','claire','daisy','diana','elena','ellie','emma','faith','grace','hailey','hazel','hope','iris','ivy','jade','jenny','jess','julia','kate','kayla','kelly','kiara','kylie','layla','leah','lily','luna','macy','madison','maria','megan','mia','nadia','naomi','nicole','nora','olivia','paige','quinn','reese','riley','ruby','sarah','savannah','sierra','sofia','stella','taylor','tessa','tiffany','tina','trinity','violet','willow','zoe','zoey']
ALL_PRENOMS = sorted(set(PRENOMS_FR_M + PRENOMS_FR_F + PRENOMS_US_M + PRENOMS_US_F))

V = "aeiouy"
C = "bcdfghjklmnpqrstvwxz"

def rc(s):
    return s[random.randint(0, len(s)-1)]

def gen_pronounceable(length):
    w = ""
    start_c = random.random() > 0.4
    for i in range(length):
        w += rc(C) if (i % 2 == (0 if start_c else 1)) else rc(V)
    return w

def gen_random(length):
    return ''.join(random.choice(string.ascii_lowercase) for _ in range(length))

def gen_length_candidates(length, count):
    s = set()
    while len(s) < count:
        u = gen_pronounceable(length) if random.random() < 0.65 else gen_random(length)
        if len(u) == length:
            s.add(u)
    return list(s)

def gen_name_candidates(names, count):
    result = list(names)
    extras = []
    suffixes = ['_', 'x', 'o', '0', '1', '2', '7', '99']
    prefixes = ['_', 'x', 'its', 'the', 'im']
    for name in names:
        for suf in suffixes:
            extras.append(name + suf)
        for pre in prefixes:
            extras.append(pre + name)
    random.shuffle(extras)
    result += extras
    seen = set()
    final = []
    for u in result:
        u = u.replace(' ', '').lower()
        if u not in seen and 1 <= len(u) <= 30:
            seen.add(u)
            final.append(u)
    random.shuffle(final)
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
        print("[*] Initialisation de la session Instagram...")
        req = urllib.request.Request("https://www.instagram.com/", headers={
            "User-Agent": self.ua,
            "Accept": "text/html",
            "Accept-Language": "fr-FR,fr;q=0.9",
        })
        try:
            resp = self.opener.open(req, timeout=15)
            resp.read()
            print(f"[*] Session OK ({len(self.cj)} cookies)")
            return True
        except Exception as e:
            print(f"[!] Erreur session: {e}")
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


def colored(text, color):
    colors = {"green": "\033[92m", "red": "\033[91m", "yellow": "\033[93m", "cyan": "\033[96m", "bold": "\033[1m", "end": "\033[0m"}
    return f"{colors.get(color, '')}{text}{colors.get('end', '')}"


def main():
    print()
    print(colored("  ██ InstaSnipe ██", "bold"))
    print(colored("  Trouve des pseudos Instagram disponibles", "cyan"))
    print()
    print("  Choisis un filtre :")
    print(f"    {colored('1', 'bold')} — Longueur (4L, 5L, 6L...)")
    print(f"    {colored('2', 'bold')} — Prenom")
    print(f"    {colored('3', 'bold')} — Mot-cle")
    print(f"    {colored('4', 'bold')} — Liste perso (tes pseudos)")
    print()

    choice = input("  Choix (1-4): ").strip()

    candidates = []

    if choice == "1":
        length = input("  Longueur (3-7): ").strip()
        try:
            length = int(length)
        except ValueError:
            length = 4
        length = max(3, min(7, length))
        candidates = gen_length_candidates(length, BATCH_SIZE)
        print(f"\n  [*] {len(candidates)} pseudos de {length} lettres generes")

    elif choice == "2":
        print("  Entre des prenoms (separes par virgule), ou ENTER pour tous :")
        names_input = input("  Prenoms: ").strip()
        if names_input:
            names = [n.strip().lower() for n in names_input.split(",") if n.strip()]
        else:
            names = ALL_PRENOMS
        candidates = gen_name_candidates(names, BATCH_SIZE)
        print(f"\n  [*] {len(candidates)} variantes generees")

    elif choice == "3":
        keyword = input("  Mot-cle: ").strip().lower().replace(" ", "")
        if not keyword:
            keyword = "user"
        candidates = gen_keyword_candidates(keyword, BATCH_SIZE)
        print(f"\n  [*] {len(candidates)} variantes de '{keyword}' generees")

    elif choice == "4":
        print("  Entre tes pseudos (un par ligne, ligne vide pour finir) :")
        while True:
            line = input("  > ").strip().replace("@", "").lower()
            if not line:
                break
            candidates.append(line)
        print(f"\n  [*] {len(candidates)} pseudos a verifier")

    else:
        print("  Choix invalide.")
        return

    if not candidates:
        print("  Aucun pseudo a verifier.")
        return

    checker = InstaChecker()
    checker.init_session()
    time.sleep(2)

    available = []
    checked = 0
    rate_limits = 0

    print(f"\n  [*] Scan en cours... (delai {DELAY_MIN}-{DELAY_MAX}s entre chaque)")
    print(f"  [*] Arret apres {MAX_RESULTS} pseudos dispos trouves")
    print()

    cur_dmin = DELAY_MIN
    cur_dmax = DELAY_MAX
    last_20 = []

    for username in candidates:
        if len(available) >= MAX_RESULTS:
            break

        if rate_limits >= 5:
            print(colored("  [!] Trop de rate limits — pause 30s...", "yellow"))
            time.sleep(30)
            rate_limits = 0
            cur_dmin = min(cur_dmin + 1, 8)
            cur_dmax = min(cur_dmax + 1, 12)
            print(colored(f"  [*] Delai ajuste: {cur_dmin:.1f}-{cur_dmax:.1f}s", "cyan"))

        checked += 1
        result = checker.check(username)
        last_20.append(result)
        if len(last_20) > 20:
            last_20.pop(0)
        if len(last_20) == 20 and last_20.count("429") / 20 < 0.1 and cur_dmin > DELAY_MIN:
            cur_dmin = max(DELAY_MIN, cur_dmin - 0.5)
            cur_dmax = max(DELAY_MAX, cur_dmax - 0.5)

        if result == "dispo":
            print(colored(f"  [~] @{username} — potentiel, re-verification...", "cyan"))
            time.sleep(random.uniform(1.5, 2.5))
            result2 = checker.check(username)
            if result2 == "dispo":
                available.append(username)
                rate_limits = 0
                print(colored(f"  >>> @{username} — CONFIRME DISPONIBLE <<<", "green"))
                print("\a", end="", flush=True)
                with open("resultats.txt", "a") as f:
                    f.write(f"@{username}  https://www.instagram.com/{username}/\n")
            else:
                rate_limits = 0
                print(f"  [x] @{username} — faux positif")
        elif result == "pris":
            rate_limits = 0
            print(f"  [ ] @{username} — pris")
        elif result == "429":
            rate_limits += 1
            print(colored(f"  [!] @{username} — rate limit (429)", "yellow"))
        else:
            print(f"  [?] @{username} — {result}")

        delay = random.uniform(cur_dmin, cur_dmax)
        time.sleep(delay)

    # Results
    print()
    print("=" * 50)
    print(f"  Verifies: {checked} | Disponibles: {len(available)}")
    print("=" * 50)
    print()

    if available:
        print(colored("  PSEUDOS DISPONIBLES :", "green"))
        print()
        for u in available:
            print(colored(f"    @{u}", "green"))
            print(f"    https://www.instagram.com/{u}/")
            print()
        print("  Pour claim un pseudo :")
        print("  1. Va dans Parametres Instagram > Modifier le profil")
        print("  2. Change ton nom d'utilisateur")
        print("  3. Fais vite — les pseudos courts partent vite !")
        print()
        print(colored(f"  Resultats sauvegardes dans: resultats.txt", "cyan"))
    else:
        print("  Aucun pseudo disponible trouve sur ce batch.")
        print("  Relance le script pour tester un nouveau lot.")
    print()


if __name__ == "__main__":
    main()
