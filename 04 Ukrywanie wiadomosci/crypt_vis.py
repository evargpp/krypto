import argparse

from stegano import (
    embed_message,
    get_image_info,
    SteganographyError,
)

CZERWONY = "\033[31m"
ZIELONY = "\033[32m"
ZOLTY = "\033[33m"
RESET = "\033[0m"

def parse_arguments():
    parser = argparse.ArgumentParser(
        prog="crypt_vis.py",
        description="Praktyczne wykorzystanie ukrywania informacji w plikach graficznych, implementacja wybranego algorytmu.",
        epilog="Projekt zaliczeniowy Podstawy kryptografii, Bartosz Grabski 59233 '2026"
    )

    parser.add_argument(
        "-O", "--output",
        type=str,
        default = "output.png",
        help="Nazwa pliku *.png wyjściowego z załączoną wiadomością (domyślnie input.png)",
        dest="output_file_name",
    )

    parser.add_argument(
        "-I", "--input",
        type=str,
        default="input.png",
        help="Nazwa pliku *.png wejściowego do załączenia wiadomości (domyślnie output.png)",
        dest="input_file_name",
    )

    parser.add_argument(
        "-s", "--show_capacity",
        type=int,
        help="Zwraca maksymalną dostępną pojemność obrazu *.png"
    )

    text_group = parser.add_argument_group(
        "Treść wiadomości do zaszyfrowania",
        "Wybierz formę oraz treść wiadomości do zaszyfrowania (domyślnie tekst)."
    )

    group_t = text_group.add_mutually_exclusive_group()

    group_t.add_argument(
        "-T", "--text",
        type=str,
        default="Przykładowa wiadomość do zaszyfrowania",
        help="Treść wiadomości do zaszyfrowania (domyślnie jakiś jest)",
        dest="text"
    )

    group_t.add_argument(
        "-F", "--file",
        type=str,
        help="Nazwa pliku z tekstem wiadomości do zaszyfrowania)",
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
    print(f"{ZIELONY}INFO{RESET} Maksymalny rozmiar wiadomości: {info['capacity_bytes']}.")

    if args.file is not None:
        try:
            with open(args.file, "r", encoding="utf-8") as file:
                args.text = file.read()
            print(f"{ZIELONY}INFO{RESET} Pobrano wiadomość z pliku {args.file}.")

        except FileNotFoundError:
            print(f"{CZERWONY}BŁĄD{RESET} Nie znaleziono pliku z wiadomością.")
            exit(1)

        except OSError as e:
            print(f"{CZERWONY}BŁĄD{RESET} Nie można odczytać pliku z wiadomością.")
            exit(1)

    print(f"{ZIELONY}INFO{RESET} Rozmiar wiadomości do zaszyfrowania: {len(args.text)}.")

    if len(args.text) > info['capacity_bytes']:
        print(f"{CZERWONY}BŁĄD{RESET} Rozmiar wiadomości przekracza pojemność obrazu.")
        exit(1)

    print(f"{ZIELONY}INFO{RESET} Plik wyjściowy z grafiką: {args.output_file_name}.")

    if args.orientation == "vertical":
        print(f"{ZIELONY}INFO{RESET} Orientacja zapisu: pionowo.")

    if args.orientation == "horizontal":
        print(f"{ZIELONY}INFO{RESET} Orientacja zapisu: poziomo.")

    print(f"{ZIELONY}INFO{RESET} Pierwszy bajt zapisywanej wiadomości: {args.start}")

    if args.length > len(args.text):
        print(f"{CZERWONY}BŁĄD{RESET} Zadeklarowany rozmiar wiadomości jest większy niż długość wiadomości.")
        exit(1)

    if args.length != 0:
        length = args.length
    else:
        length = len(args.text)

    print(f"{ZIELONY}INFO{RESET} Długość wiadomości do zapisania w obrazie: {length}")

    result = embed_message(
        args.input_file_name,
        args.output_file_name,
        args.text,
        args.start,
        length
    )