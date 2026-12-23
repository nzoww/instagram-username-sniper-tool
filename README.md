# InstaSnipe

Finds available Instagram usernames by checking profiles directly.

## How it works

The script generates username candidates based on your chosen filter, then checks each one against Instagram. A profile that returns HTTP 404 ("Page Not Found") means the username is available.

## Filters

| Filter | Description |
|--------|-------------|
| **Length (xL)** | Generates pronounceable or random usernames of a specific length (3L to 7L) |
| **First name** | Scans first names from a database of 250+ FR/US names, with variants |
| **Keyword** | Generates variations around a keyword (prefix, suffix, exact) |
| **Custom list** | Check specific usernames you enter |

## Usage

No dependencies required — uses only Python standard library.

```bash
python3 instasnipe.py
```

The interactive menu guides you through filter selection. Results show confirmed available usernames with direct Instagram links.

## Configuration

Edit the constants at the top of `instasnipe.py`:

```python
DELAY_MIN = 4      # min seconds between requests
DELAY_MAX = 7      # max seconds between requests
MAX_RESULTS = 10   # stop after finding X available usernames
BATCH_SIZE = 100   # number of candidates to check per run
```

Increase delays if you get rate-limited (429 errors). A residential IP (home wifi) works best — cloud/datacenter IPs get heavily throttled by Instagram.

## Notes

- Run from a residential IP for best results
- The script adds delays between requests to avoid rate limiting
- 4-letter usernames are extremely rare — try 5L+ for better odds
- Rerun the script for a fresh batch of candidates each time
