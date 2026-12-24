# InstaSnipe

Finds available Instagram usernames. Two modes: GUI app or CLI terminal.

## GUI App (recommended)

Modern desktop app with real-time scanning, progress bar, and stats.

```bash
pip install customtkinter
python3 instasnipe_app.py
```

**Features:**
- Dark theme with rounded UI
- Filter tabs: Length (3L-7L), Prenom, Mot-cle, Exact
- Adjustable batch size (100 to 100,000)
- Live progress bar with speed counter (pseudos/min)
- Results auto-saved to `resultats.txt`

## CLI Mode

No dependencies required — uses only Python standard library.

```bash
python3 instasnipe.py
```

Interactive menu with the same filters. Results shown in terminal and saved to `resultats.txt`.

## Filters

| Filter | Description |
|--------|-------------|
| **Length (xL)** | Pronounceable or random usernames of a specific length (3L to 7L) |
| **First name** | 250+ FR/US names with variants (_suffix, prefix, etc.) |
| **Keyword** | Variations around a keyword (prefix, suffix, separator) |
| **Custom list** | Check specific usernames you enter |

## How it works

Checks each username against Instagram profiles. HTTP 404 = available. Saves results to `resultats.txt` as they're found — safe to leave running overnight.

## Configuration

Edit the constants at the top of either script:

```python
DELAY_MIN = 1.5    # min seconds between requests
DELAY_MAX = 3      # max seconds between requests
```

Increase delays if you get rate-limited (429 errors). A residential IP (home wifi) works best — cloud/datacenter IPs get heavily throttled by Instagram.

## Install on Chromebook

```bash
sudo apt update && sudo apt install git python3-tk -y
pip install customtkinter
git clone https://github.com/nzoww/instagram-username-sniper-tool.git
cd instagram-username-sniper-tool
python3 instasnipe_app.py
```

## Notes

- Run from a residential IP for best results
- 4-letter usernames are rare — try 5L+ for better odds
- Press Ctrl+C (CLI) or click "ARRETER" (GUI) to stop anytime
- Results saved in `resultats.txt` even if you stop early
