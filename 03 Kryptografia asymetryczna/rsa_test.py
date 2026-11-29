import random
import math
import argparse

CZERWONY = "\033[31m"
ZIELONY = "\033[32m"
ZOLTY = "\033[33m"
RESET = "\033[0m"

def parse_arguments():
    parser = argparse.ArgumentParser(
        prog="rsa_test.py",
        description="Implementacja publicznego systemu kryptograficznego w oparciu o algorytm RSA",
        epilog="Projekt zaliczeniowy Podstawy kryptografii, Bartosz Grabski 59233 '2026"
    )

    parser.add_argument(
        "-M", "--message",
        type=str,
        default="To jest przykladowa wiadomosc do testowania RSA123",
        help="Wiadomość do zaszyfrowania (domyślnie To jest przykladowa wiadomosc do testowania RSA123)",
        dest="message",
    )

    return parser.parse_args()

def generate_prime():
    while True:
        number = random.randint(1000, 9999)

        if number > 1 and all(
            number % i != 0
            for i in range(2, math.isqrt(number) + 1)
        ):
            return number

def generate_keys():
    p = generate_prime()
    q = generate_prime()

    while p == q:
        q = generate_prime()

    n = p * q
    phi = (p - 1) * (q - 1)

    e = 65537

    while math.gcd(e, phi) != 1:
        e += 2

    d = pow(e, -1, phi)

    public_key = (e, n)
    private_key = (d, n)

    return public_key, private_key

def generate_message():
    message = "To jest przykladowa wiadomosc do testowania RSA123"
    return message[:50].ljust(50)

def encrypt(message, public_key):
    e, n = public_key

    encrypted = []

    for char in message:
        m = ord(char)
        c = pow(m, e, n)
        encrypted.append(c)

    return encrypted

def decrypt(encrypted, private_key):
    d, n = private_key

    decrypted = ""

    for char in encrypted:
        m = pow(char, d, n)
        decrypted += chr(m)

    return decrypted

def main():
    args = parse_arguments()

    public_key, private_key = generate_keys()

    message = args.message[:50].ljust(50)

    encrypted = encrypt(message, public_key)

    decrypted = decrypt(encrypted, private_key)

    print(f"{ZIELONY}INFO{RESET} Wiadomość oryginalna (okrojona do 50 znaków): {message}.")
    print(f"{ZIELONY}INFO{RESET} Klucz publiczny: {public_key}.")
    print(f"{ZIELONY}INFO{RESET} Klucz prywatny: {private_key}.")

    print(f"{ZIELONY}INFO{RESET} Wiadomość zaszyfrowana: {encrypted}.")
    print(f"{ZIELONY}INFO{RESET} Wiadomość odszyfrowana: {decrypted}.")

    if message == decrypted:
        print(f"{ZIELONY}INFO{RESET} Wiadomość poprawnie odszyfrowana.")
    else:
        print(f"{CZERWONY}BŁĄD{RESET} Wiadomość niepoprawnie odszyfrowana.")



if __name__ == "__main__":
    main()