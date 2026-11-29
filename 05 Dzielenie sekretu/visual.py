
import argparse
import random
import sys
from pathlib import Path
from PIL import Image

CZERWONY = "\033[31m"
ZIELONY = "\033[32m"
ZOLTY = "\033[33m"
RESET = "\033[0m"

def validate_image(image_path):
    image_path = Path(image_path)

    if not image_path.is_file():
        raise FileNotFoundError(
            f"Nie znaleziono pliku: {image_path}"
        )

    try:
        image = Image.open(image_path)
        image.load()

    except Exception as error:
        raise ValueError(
            f"Nie można odczytać obrazu: {error}"
        )

    # Konwersja do skali szarości.
    image = image.convert("L")

    # Progowanie:
    # 0-127   -> czarny
    # 128-255 -> biały
    image = image.point(
        lambda pixel: 0 if pixel < 128 else 255,
        mode="1"
    )

    return image


def generate_shares(input_path, share1_path, share2_path):
    image = validate_image(input_path)

    width, height = image.size

    # Każdy piksel zostaje podzielony na dwa subpiksele.
    new_width = width * 2

    # Utworzenie dwóch pustych obrazów.
    share1 = Image.new("1", (new_width, height))
    share2 = Image.new("1", (new_width, height))

    # Dostęp do pikseli obrazów.
    pixels = image.load()
    pixels1 = share1.load()
    pixels2 = share2.load()

    # Przetwarzanie każdego piksela obrazu wejściowego.
    for y in range(height):
        for x in range(width):

            # Losowanie jednego z dwóch możliwych wzorców.
            if random.randint(0, 1) == 0:
                pattern = (0, 255)
            else:
                pattern = (255, 0)

            # Odczyt piksela oryginalnego.
            pixel = pixels[x, y]

            # Współrzędne dwóch subpikseli.
            x1 = x * 2
            x2 = x1 + 1

            # Pierwszy udział otrzymuje wylosowany wzorzec.
            pixels1[x1, y] = pattern[0]
            pixels1[x2, y] = pattern[1]

            if pixel == 0:
                # PIKSEL CZARNY:
                # Drugi udział otrzymuje wzorzec przeciwny.
                pixels2[x1, y] = pattern[1]
                pixels2[x2, y] = pattern[0]

            else:
                # PIKSEL BIAŁY:
                # Drugi udział otrzymuje identyczny wzorzec.
                pixels2[x1, y] = pattern[0]
                pixels2[x2, y] = pattern[1]

    # Zapis udziałów do plików PNG.
    share1.save(share1_path, format="PNG")
    share2.save(share2_path, format="PNG")

    print(f"{ZOLTY}INFO{RESET} Wygenerowano plik 1: {share1_path}")
    print(f"{ZOLTY}INFO{RESET} Wygenerowano plik 2: {share2_path}")

    print(f"{ZOLTY}INFO{RESET} Rozmiar oryginału: {width} x {height}")
    print(f"{ZOLTY}INFO{RESET} Rozmiar udziałów: {new_width} x {height}")


def reconstruct_image(share1_path, share2_path, output_path):
    # Wczytanie udziałów.
    image1 = validate_image(share1_path)
    image2 = validate_image(share2_path)

    # Sprawdzenie zgodności wymiarów.
    if image1.size != image2.size:
        raise ValueError(
            "Udziały mają różne rozmiary!"
        )

    width, height = image1.size

    # Szerokość udziałów musi być parzysta.
    if width % 2 != 0:
        raise ValueError(
            "Nieprawidłowa szerokość udziałów!"
        )

    # Dostęp do pikseli.
    pixels1 = image1.load()
    pixels2 = image2.load()

    # Utworzenie obrazu wynikowego.
    reconstructed = Image.new(
        "1",
        (width, height)
    )

    result = reconstructed.load()

    # Nakładanie udziałów.
    for y in range(height):
        for x in range(width):

            # Jeżeli przynajmniej jeden subpiksel jest czarny,
            # wynikowy subpiksel również jest czarny.
            if pixels1[x, y] == 0 or pixels2[x, y] == 0:
                result[x, y] = 0
            else:
                result[x, y] = 255

    # Zapis obrazu wynikowego.
    reconstructed.save(output_path, format="PNG")

    print(f"{ZOLTY}INFO{RESET} Obraz wynikowy: {output_path}")
    print(f"{ZOLTY}INFO{RESET} Rozmiar obrazu: {width} x {height}")


def create_parser():
    parser = argparse.ArgumentParser(
        prog="VisualCrypto",
        description=(
            "Kryptografia wizualna - schemat progowy (2, 2).\n"
            "Program umożliwia podział obrazu na dwa udziały "
            "oraz ich późniejsze składanie."
        ),
        epilog=(
            "Przykłady:\n"
            "  Podział: python main.py -e input.png\n"
            "  Składanie: python main.py -d share1.png share2.png"
        ),
        formatter_class=argparse.RawTextHelpFormatter
    )

    # Grupa operacji - można wybrać tylko jedną.
    operation = parser.add_mutually_exclusive_group(
        required=True
    )

    operation.add_argument(
        "-e", "--encrypt",
        metavar="IMAGE",
        help="Generuje dwa obrazy z obrazu wejściowego."
    )

    operation.add_argument(
        "-d", "--decrypt",
        nargs=2,
        metavar=("SHARE1", "SHARE2"),
        help="Składa dwa udziały w jeden obraz."
    )

    # Parametry zapisu udziałów.
    parser.add_argument(
        "-o", "--output",
        nargs=2,
        metavar=("SHARE1", "SHARE2"),
        default=("share1.png", "share2.png"),
        help=(
            "Nazwy plików wynikowych udziałów "
            "(domyślnie: share1.png share2.png)."
        )
    )

    # Parametr zapisu obrazu wynikowego.
    parser.add_argument(
        "-O", "--output-image",
        default="reconstructed.png",
        metavar="FILE",
        help=(
            "Nazwa obrazu wynikowego "
            "(domyślnie: reconstructed.png)."
        )
    )

    return parser

def parse_arguments():
    parser = argparse.ArgumentParser(
        prog="visual.py",
        description="Zapoznanie się z innymi metodami ukrywania wiadomości i schematami progowymi, implementacja algorytmu podziału obrazu z ukrytą wiadomością na 2 udziały oraz składanie udziałów. Wykorzystywanie algorytmu RSA do podpisu cyfrowego",
        epilog="Projekt zaliczeniowy Podstawy kryptografii, Bartosz Grabski 59233 '2026"
    )

    # Grupa operacji - można wybrać tylko jedną.
    operation = parser.add_mutually_exclusive_group(
        required=True
    )

    operation.add_argument(
        "-e", "--encrypt",
        metavar="IMAGE",
        help="Generuje dwa pliki z zaszyfrowanym obrazem z obrazu wejściowego."
    )

    operation.add_argument(
        "-d", "--decrypt",
        nargs=2,
        metavar=("SHARE1", "SHARE2"),
        help="Składa dwa pliki w jeden obraz."
    )

    # Parametry zapisu udziałów.
    parser.add_argument(
        "-o", "--output",
        nargs=2,
        metavar=("SHARE1", "SHARE2"),
        default=("share1.png", "share2.png"),
        help=(
            "Nazwy plików wynikowych udziałów "
            "(domyślnie: share1.png share2.png)."
        )
    )

    # Parametr zapisu obrazu wynikowego.
    parser.add_argument(
        "-O", "--output-image",
        default="reconstructed.png",
        metavar="FILE",
        help=(
            "Nazwa obrazu wynikowego "
            "(domyślnie: reconstructed.png)."
        )
    )

    return parser.parse_args()


def main():
    args = parse_arguments()


    try:

        if args.encrypt:

            generate_shares(
                args.encrypt,
                args.output[0],
                args.output[1]
            )

        elif args.decrypt:

            reconstruct_image(
                args.decrypt[0],
                args.decrypt[1],
                args.output_image
            )

    except FileNotFoundError as error:
        print(f"\n[BŁĄD] {error}")
        sys.exit(1)

    except ValueError as error:
        print(f"\n[BŁĄD] {error}")
        sys.exit(1)

    except PermissionError:
        print(
            "\n[BŁĄD] Brak uprawnień do odczytu lub zapisu pliku."
        )
        sys.exit(1)

    except Exception as error:
        print(f"\n[NIEOCZEKIWANY BŁĄD] {error}")
        sys.exit(1)


if __name__ == "__main__":
    main()
