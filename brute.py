
import string
import itertools
import time
import sys

def estimate_total_attempts(charset_size: int, max_length: int) -> int:
    total = 0
    for L in range(1, max_length + 1):
        total += pow(charset_size, L)
    return total

def brute_force_cracker(target_password: str, charset: str, max_length: int, progress_every: int = 100_0000):
    attempts = 0
    start = time.time()
    charset_size = len(charset)
    total_est = estimate_total_attempts(charset_size, max_length)

    print(f"Charset size: {charset_size}")
    print(f"Max length: {max_length}")
    print(f"Estimated total attempts (upper bound): {total_est:,}")
    print("WARNING: search space grows exponentially. This will be VERY slow for large charsets/lengths.\n")

    for length in range(1, max_length + 1):
        for guess_tuple in itertools.product(charset, repeat=length):
            attempts += 1
            guess = "".join(guess_tuple)
            if attempts % progress_every == 0:
                elapsed = time.time() - start
                rate = attempts / elapsed if elapsed > 0 else float('inf')
                print(f"[{attempts:,}] attempts, elapsed {elapsed:.1f}s, rate {rate:.1f} attempts/s — current guess (len {length}): {guess!r}")

            
            if guess == target_password:
                elapsed = time.time() - start
                print("\nPassword cracked!")
                print(f"Password: {guess!r}")
                print(f"Attempts: {attempts:,}")
                print(f"Elapsed time: {elapsed:.2f} seconds")
                return attempts, guess

    elapsed = time.time() - start
    print(f"\nPassword not found after {attempts:,} attempts (elapsed {elapsed:.2f}s).")
    return attempts, None

if __name__ == "__main__":
    character_set = string.ascii_letters + string.digits 

    password_to_crack = "admin"

    
    max_pass_length = 8

    
    progress_every = 500_000
    CONFIRM = True 
    if not CONFIRM:
        print("Set CONFIRM = True only if you are authorized to run this test. Exiting.")
        sys.exit(1)

    print(f"Starting brute-force simulation for password (len {len(password_to_crack)}).")
    brute_force_cracker(password_to_crack, character_set, max_pass_length, progress_every)
