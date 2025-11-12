
"""
word_passphrase.py

Generate a password / passphrase by randomly combining words from a dictionary file.

Dictionary format:
  - Plain text file with one word per line (common English words, nouns, verbs, etc.).
  - Example: /usr/share/dict/words or a smaller curated list.

Usage examples:
  python3 word_passphrase.py --dict words.txt        # default 4 words, hyphen separated
  python3 word_passphrase.py -n 6 -s " " -c Title    # 6 words, space separated, Title case each word
  python3 word_passphrase.py -n 4 --digits 2 --symbols 1
"""

import argparse
import secrets
import math
from typing import List

DEFAULT_SEPARATOR = "-"
DEFAULT_NUM_WORDS = 4
DEFAULT_DICT_PATH = "words.txt"

SYMBOLS = "!@#$%^&*()-_=+[]{};:,.<>?/"

def load_words(path: str) -> List[str]:
    words = []
    with open(path, "r", encoding="utf-8", errors="ignore") as fh:
        for line in fh:
            w = line.strip()
            if not w:
                continue
            # filter out words with spaces and control chars
            if " " in w or "\t" in w:
                continue
            words.append(w)
    if not words:
        raise ValueError(f"No usable words found in {path}")
    return words

def choose_words(words: List[str], count: int) -> List[str]:
    return [secrets.choice(words) for _ in range(count)]

def apply_case(word: str, mode: str) -> str:
    if mode == "lower":
        return word.lower()
    if mode == "upper":
        return word.upper()
    if mode == "title":
        return word.capitalize()
    return word  # "as-is"

def estimate_entropy(num_words: int, vocab_size: int, extra_bits: float = 0.0) -> float:
    # Each word contributes log2(vocab_size) bits, plus any extra bits (digits/symbols)
    return num_words * math.log2(vocab_size) + extra_bits

def main():
    p = argparse.ArgumentParser(description="Generate a random passphrase from a word list.")
    p.add_argument("--dict", "-d", default=DEFAULT_DICT_PATH, help="Path to dictionary file (one word per line).")
    p.add_argument("--num", "-n", type=int, default=DEFAULT_NUM_WORDS, help="Number of words in the passphrase.")
    p.add_argument("--sep", "-s", default=DEFAULT_SEPARATOR, help="Separator between words (default: '-')")
    p.add_argument("--case", "-c", choices=["as-is", "lower", "upper", "title"], default="as-is",
                   help="Casing for each word (default: as-is).")
    p.add_argument("--digits", type=int, default=0, help="Append this many random digits to the passphrase.")
    p.add_argument("--symbols", type=int, default=0, help="Append this many random symbols to the passphrase.")
    p.add_argument("--no-newline", action="store_true", help="Don't print a trailing newline (useful for scripting).")
    args = p.parse_args()

    words = load_words(args.dict)
    if args.num < 1:
        raise SystemExit("Number of words must be >= 1")

    chosen = choose_words(words, args.num)
    chosen = [apply_case(w, args.case) for w in chosen]
    passphrase_core = args.sep.join(chosen)

    extras = []
    extra_bits = 0.0
    if args.digits > 0:
        for _ in range(args.digits):
            extras.append(secrets.choice("0123456789"))
        # digits: log2(10^k) = k * log2(10)
        extra_bits += args.digits * math.log2(10)
    if args.symbols > 0:
        for _ in range(args.symbols):
            extras.append(secrets.choice(SYMBOLS))
        extra_bits += args.symbols * math.log2(len(SYMBOLS))

    # Optionally shuffle extras so they don't always appear in the same order
    if extras:
        # shuffle deterministically using secrets
        for i in range(len(extras)-1, 0, -1):
            j = secrets.randbelow(i+1)
            extras[i], extras[j] = extras[j], extras[i]

    passphrase = passphrase_core + ("".join(extras) if extras else "")

    # Entropy estimate (approx)
    entropy_bits = estimate_entropy(args.num, len(words), extra_bits)
    entropy_rounded = round(entropy_bits, 1)

    # Output
    end_char = "" if args.no_newline else "\n"
    print(passphrase, end=end_char)
    # Helpful info
    print(f"\n# info: words chosen: {args.num}, vocab size: {len(words)}", end="\n")
    print(f"# info: approx entropy: {entropy_rounded} bits (higher is better)", end="\n")
    if extras:
        print(f"# info: appended {args.digits} digits and {args.symbols} symbols", end="\n")
    print("# tip: use at least 3-4 words from a large vocabulary OR add extra entropy (digits/symbols).")

if __name__ == "__main__":
    main()
