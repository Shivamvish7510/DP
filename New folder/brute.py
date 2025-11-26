import itertools
import string

def brute_force(password):
    # characters = ( string.ascii_lowercase +      # a–z
    #     string.ascii_uppercase +      # A–Z
    #     string.digits +               # 0–9
    #     string.punctuation )      
    characters = string.digits  # 0-9 only for numeric password
    password = str(password)  # ensure password is a string              
    cout = 0
    
    for length in range(1, 6):  # try length 1 to 5
        for attempt in itertools.product(characters, repeat=length):
            attempt = ''.join(attempt)
            cout += 1
            print("Trying:", attempt)
            
            if attempt == password:
                print("\nPassword found:", attempt ,"after", cout, "attempts.")
                return attempt
    
    print("Password not found.")
    return None


# -------------------------
# Example Password
# -------------------------
password = 12345  # change this
brute_force(password)
