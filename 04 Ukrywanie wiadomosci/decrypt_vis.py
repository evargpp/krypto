import argparse

from stegano import (
    extract_message,
    get_image_info,
    SteganographyError,
)

CZERWONY = "\033[31m"
ZIELONY = "\033[32m"
ZOLTY = "\033[33m"
RESET = "\033[0m"

def parse_arguments():
    parser = argparse.ArgumentParser(
        prog="decrypt_vis.py",
        description="Praktyczne wykorzystanie ukrywania informacji w plikach graficznych, implementacja wybranego algorytmu.",
        epilog="Projekt zaliczeniowy Podstawy kryptografii, Bartosz Grabski 59233 '2026"
    )

    parser.add_argument(
        "-I", "--input",
        type=str,
        default="output.png",
        help="Nazwa pliku *.png wejściowego z załączoną wiadomością (domyślnie output.png)",
        dest="input_file_name",
    )


    parser.add_argument(
        "-F", "--file",
        type=str,
        help="Nazwa pliku do zapisania wiadomości (domyślnie message_decrypt.txt)",
        dest="file"
    )

    orientation_group = parser.add_argument_group(
        "Orientacja zapisanej wiadomości",
        "Wybierz orientację zapisu wiadomości w obrazie (domyślnie pozioma)."
    )

    group = orientation_group.add_mutually_exclusive_group()

    group.add_argument(
        "-H", "--horizontal",
        dest="orientation",
        action="store_const",
        const="horizontal",
        help="Orientacja pozioma (domyślna)"
    )

    group.add_argument(
        "-V", "--vertical",
        dest="orientation",
        action="store_const",
        const="vertical",
        help="Orientacja pionowa"
    )

    parser.set_defaults(orientation="horizontal")

    localization_group = parser.add_argument_group(
        "Lokalizacja wiadomości w pliku",
        "Wybierz lokalizację zapisu wiadomości w obrazie (domyślnie od początku, w pierwszych 32bitach zapisana długość wiadomości)."
    )

    localization_group.add_argument(
        "-S", "--start",
        type=int,
        default=0,
        help="Bajt startowy początku wiadomości (domyślnie 0)"
    )

    localization_group.add_argument(
        "-L", "--length",
        type=int,
        default=0,
        help="Długość wiadomości (domyślnie długość podanego łańcucha)"
    )

    return parser.parse_args()


if __name__ == "__main__":
    args = parse_arguments()

    print(f"{ZIELONY}INFO{RESET} Plik wejściowy z grafiką: {args.input_file_name}.")

    try:
        info = get_image_info(args.input_file_name)
    except SteganographyError as exc:
        print(f"{CZERWONY}BŁĄD{RESET} Błąd pliku wejściowego.")
        exit(1)

    print(f"{ZIELONY}INFO{RESET} Wymiary obrazu: {info['width']} × {info['height']} px.")
    print(f"{ZIELONY}INFO{RESET} Liczba pikseli: {info['pixels']}.")

    print(f"{ZIELONY}INFO{RESET} Pierwszy bajt wiadomości do odszyfrowania: {args.start}.")
    print(f"{ZIELONY}INFO{RESET} Rozmiar wiadomości do odszyfrowania: {args.length}.")

    if args.orientation == "vertical":
        print(f"{ZIELONY}INFO{RESET} Orientacja odczytu: pionowo.")

    if args.orientation == "horizontal":
        print(f"{ZIELONY}INFO{RESET} Orientacja odczytu: poziomo.")

    message = extract_message(args.input_file_name, args.start, args.length)

    print(f"{ZIELONY}INFO{RESET} Odczytana wiadomość:")
    print(f"{message}")
