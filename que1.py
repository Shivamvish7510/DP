def caesar_encrypt(text, shift):
    result = ""
    for char in text:
        if char.isalpha():  
            shift_base = 65 if char.isupper() else 97  
            result += chr((ord(char) - shift_base + shift) % 26 + shift_base)
        else:
            result += char  
    return result


def caesar_decrypt(cipher_text, shift):
    return caesar_encrypt(cipher_text, -shift)  


message = input("Enter the message: ")
shift = int(input("Enter shift value (e.g. 3): "))

encrypted = caesar_encrypt(message, shift)
print("Encrypted message:", encrypted)

decrypted = caesar_decrypt(encrypted, shift)
print("Decrypted message:", decrypted)
