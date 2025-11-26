import random
import string

def generate_strong_password(length=4):
    characters = string.ascii_letters + string.digits + string.punctuation
    password = ''.join(random.choice(characters) for _ in range(length))
    return password

print("Strong Password:", generate_strong_password(4))
