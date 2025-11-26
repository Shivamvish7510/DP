# secure hash algorithm 256
import hashlib
def create_hash_256(password_string):
    password_in_byte = password_string.encode('utf-8')
    print("password in byte : ", password_in_byte)
    hash_object = hashlib.sha256(password_in_byte)
    print("Password Object: ", hash_object)
    hashed_password = hash_object.hexdigest()
    return hashed_password

password = input("Enter your password: ")
print("The password is:", password)
hashed_password = create_hash_256(password) 
print("The hashed password is:", hashed_password)

# Output: The hashed password is: <hashed_value>


# def hash_pass(passw):
#     return (hashlib.sha256(passw.encode("utf-8"))).hexdigest()

# password = input("Enter your password: ")
# hashed_password = hash_pass(password)   
# print("The hashed password is:", hashed_password)