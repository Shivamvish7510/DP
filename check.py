
"""
check_pwned_passwords.py

Reads an input file containing "username,password" pairs (one per line),
checks each password against Have I Been Pwned's Pwned Passwords range API
(using k-anonymity), and writes results to stdout or CSV.

Usage:
    python3 check_pwned_passwords.py --input credentials.txt --output results.csv

Input file format:
    alice,Password123
    bob,letmein
    charlie,admin123

Only the first comma on each line is used to split username and password
(so passwords may contain commas if you put them after the first comma).
"""

import argparse
import hashlib
import requests
import time
import csv
import sys
from typing import Dict, Optional, Tuple

API_RANGE_URL = "https://api.pwnedpasswords.com/range/{}"
USER_AGENT = "check-pwned-passwords-script/1.0"

def sha1_hex(s: str) -> str:
    """Return uppercase SHA-1 hex digest of the given string."""
    return hashlib.sha1(s.encode('utf-8', errors='ignore')).hexdigest().upper()

def query_range(prefix: str, session: requests.Session, retries: int = 3, backoff: float = 1.0) -> Optional[str]:
    """
    Query the HIBP range API for a 5-char prefix.
    Returns raw response text (lines of 'HASH_SUFFIX:COUNT') or None on failure.
    """
    url = API_RANGE_URL.format(prefix)
    headers = {"User-Agent": USER_AGENT}
    for attempt in range(1, retries + 1):
        try:
            resp = session.get(url, headers=headers, timeout=10)
            if resp.status_code == 200:
                return resp.text
            else:
                # For non-200, print and maybe retry
                print(f"[WARN] range API returned status {resp.status_code} for prefix {prefix}.", file=sys.stderr)
        except requests.RequestException as e:
            print(f"[WARN] network error querying prefix {prefix}: {e}", file=sys.stderr)

        # backoff before retry
        time.sleep(backoff * attempt)

    print(f"[ERROR] Failed to get data for prefix {prefix} after {retries} attempts.", file=sys.stderr)
    return None

def parse_range_response(resp_text: str) -> Dict[str, int]:
    """
    Parse the range API response text into a dict mapping suffix -> count.
    Response lines look like: "E3CDEB0A7E4B1A2B3C4D5E6F7A8B9CDEF:12345"
    Suffixes in the response are uppercase hex and do NOT include the first 5 chars.
    """
    result = {}
    for line in resp_text.splitlines():
        if not line:
            continue
        parts = line.split(':')
        if len(parts) != 2:
            continue
        suffix = parts[0].strip().upper()
        try:
            count = int(parts[1].strip())
        except ValueError:
            count = 0
        result[suffix] = count
    return result

def check_password_pwned(password: str, cache: Dict[str, Dict[str,int]], session: requests.Session) -> Tuple[bool, int]:
    """
    Returns (is_pwned, count). count is 0 if not found or on failure.
    Uses cache to avoid repeated API calls for the same prefix.
    """
    sha1 = sha1_hex(password)
    prefix, suffix = sha1[:5], sha1[5:]
    if prefix not in cache:
        resp_text = query_range(prefix, session)
        if resp_text is None:
            cache[prefix] = {}  # mark as empty to avoid repeated failing calls
        else:
            cache[prefix] = parse_range_response(resp_text)
        # Respectful short sleep to avoid hammering (Pwned Passwords is public, but be polite)
        time.sleep(0.1)

    suffixes = cache.get(prefix, {})
    count = suffixes.get(suffix, 0)
    return (count > 0, count)

def process_file(input_path: str, output_path: Optional[str], show_counts: bool, verbose: bool):
    session = requests.Session()
    cache: Dict[str, Dict[str,int]] = {}
    results = []

    with open(input_path, 'r', encoding='utf-8') as fh:
        lines = fh.readlines()

    total = len(lines)
    print(f"Processing {total} lines from {input_path}...")

    for i, raw in enumerate(lines, start=1):
        line = raw.strip()
        if not line or line.startswith('#'):
            if verbose:
                print(f"[SKIP] empty/comment line {i}")
            continue

        # Split on first comma only so password can contain commas
        if ',' not in line:
            print(f"[WARN] line {i} has no comma and will be skipped: {line}", file=sys.stderr)
            continue

        username, password = line.split(',', 1)
        username = username.strip()
        password = password.strip()

        if not password:
            print(f"[WARN] empty password for user '{username}' on line {i} - skipping", file=sys.stderr)
            continue

        is_pwned, count = check_password_pwned(password, cache, session)
        results.append((username, password, is_pwned, count))

        status = "PWNED" if is_pwned else "OK"
        if show_counts:
            print(f"[{i}/{total}] {username}: {status} (seen {count} times)" )
        else:
            print(f"[{i}/{total}] {username}: {status}")

    if output_path:
        with open(output_path, 'w', newline='', encoding='utf-8') as outfh:
            writer = csv.writer(outfh)
            writer.writerow(['username','password','pwned','count'])
            for (u, p, pwned, c) in results:
                writer.writerow([u, p, pwned, c])
        print(f"Results written to {output_path}")

def parse_args():
    p = argparse.ArgumentParser(description="Check passwords against Have I Been Pwned (Pwned Passwords) using k-anonymity.")
    p.add_argument("--input", "-i", required=True, help="Input file (username,password per line)")
    p.add_argument("--output", "-o", help="Optional CSV output file to save results")
    p.add_argument("--show-counts", action="store_true", help="Show the number of occurrences reported by HIBP")
    p.add_argument("--verbose", "-v", action="store_true", help="Verbose output (skip/comments info)")
    return p.parse_args()

if __name__ == "__main__":
    args = parse_args()
    process_file(args.input, args.output, args.show_counts, args.verbose)
