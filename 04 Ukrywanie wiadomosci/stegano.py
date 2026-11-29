from pathlib import Path
from PIL import Image


HEADER_SIZE_BITS = 32
BITS_PER_PIXEL = 1
MAX_MESSAGE_BYTES = (2**32) - 1


class SteganographyError(Exception):
    """Wyjątek zgłaszany w przypadku błędów operacji steganograficznych."""


def load_grayscale_image(image_path):
    try:
        with Image.open(image_path) as source:
            return source.convert("L")
    except (OSError, ValueError) as exc:
        raise SteganographyError(
            f"Nie można otworzyć obrazu: {exc}"
        ) from exc


def image_capacity_bytes(image):
    """
    Oblicza maksymalną liczbę bajtów wiadomości możliwych do zapisania.

    Jeden piksel przechowuje jeden bit.
    Pierwsze 32 piksele są zarezerwowane na nagłówek, który przechowuje
    długość wiadomości w bajtach.

    Pojemność:
        (liczba_pikseli - 32) bitów / 8

    Wynik jest zaokrąglany w dół, ponieważ niepełny bajt nie może
    reprezentować kolejnego znaku/bajtu wiadomości.
    """
    total_pixels = image.width * image.height
    available_bits = total_pixels - HEADER_SIZE_BITS

    if available_bits < 0:
        return 0

    return available_bits // 8


def _bytes_to_bits(data):
    """
    Zamienia bajty na listę bitów.

    Kolejność jest najpierw od najbardziej znaczącego bitu (MSB)
    do najmniej znaczącego bitu każdego bajtu.

    Przykład:
        01000001 (litera A) -> [0, 1, 0, 0, 0, 0, 0, 1]
    """
    bits = []
    for byte in data:
        for shift in range(7, -1, -1):
            bits.append((byte >> shift) & 1)
    return bits


def _bits_to_bytes(bits):
    """
    Składa listę bitów w bajty, czytając po osiem bitów.

    Funkcja zakłada, że liczba bitów jest wielokrotnością ośmiu.
    """
    if len(bits) % 8 != 0:
        raise SteganographyError("Liczba bitów nie jest wielokrotnością 8.")

    result = bytearray()

    for start in range(0, len(bits), 8):
        value = 0

        for bit in bits[start:start + 8]:
            value = (value << 1) | bit

        result.append(value)

    return bytes(result)


def _write_bit(pixel_value, bit):
    """
    Zapisuje jeden bit w najmniej znaczącym bicie wartości piksela.

    Operacja:
        nowa_wartość = (stara_wartość & 254) | bit

    Liczba 254 ma zapis binarny 11111110, więc wyzerowany zostaje
    wyłącznie najmniej znaczący bit. Następnie wstawiamy bit wiadomości.

    Maksymalna zmiana jasności pojedynczego piksela wynosi 1.
    """
    return (pixel_value & 0b11111110) | bit


def _read_bit(pixel_value):
    """Odczytuje najmniej znaczący bit wartości piksela."""
    return pixel_value & 1


def embed_message(input_image_path, output_image_path, message, start, length):
    if not isinstance(message, str):
        raise SteganographyError("Wiadomość musi być tekstem.")

    if not isinstance(start, int) or start < 0:
        raise SteganographyError("Parametr start musi być nieujemną liczbą całkowitą.")

    if not isinstance(length, int) or length < 0:
        raise SteganographyError("Parametr length musi być nieujemną liczbą całkowitą.")

    # Kodowanie tekstu do bajtów UTF-8.
    message_bytes = message.encode("utf-8")

    # Sprawdzamy, czy wiadomość zawiera wystarczającą liczbę bajtów.
    if length > len(message_bytes):
        raise SteganographyError(
            f"Podana długość ({length} B) przekracza "
            f"długość wiadomości ({len(message_bytes)} B)."
        )

    # Pobieramy wyłącznie określoną liczbę bajtów wiadomości.
    message_bytes = message_bytes[:length]

    # Wczytujemy obraz w skali szarości.
    image = load_grayscale_image(input_image_path)

    # Pobieramy wszystkie piksele obrazu.
    pixels = list(image.getdata())

    # Każdy bajt wymaga 8 pikseli.
    required_pixels = length * 8

    # Sprawdzamy, czy wiadomość zmieści się w obrazie
    # od wskazanego indeksu start.
    if start + required_pixels > len(pixels):
        raise SteganographyError(
            f"Brak miejsca na wiadomość. "
            f"Wymagane piksele: {required_pixels}, "
            f"dostępne piksele: {len(pixels) - start}."
        )

    # Zamieniamy wiadomość na ciąg bitów.
    message_bits = _bytes_to_bits(message_bytes)

    # Osadzamy kolejne bity wiadomości w pikselach.
    for index, bit in enumerate(message_bits):

        # Indeks piksela uwzględnia przesunięcie start.
        pixel_index = start + index

        # Modyfikujemy wyłącznie najmniej znaczący bit.
        pixels[pixel_index] = _write_bit(
            pixels[pixel_index],
            bit
        )

    # Tworzymy nowy obraz z odpowiednio zmodyfikowanymi pikselami.
    result = Image.new("L", image.size)
    result.putdata(pixels)

    # Zapisujemy obraz w bezstratnym formacie PNG.
    try:
        result.save(output_image_path, format="PNG")
    except OSError as exc:
        raise SteganographyError(
            f"Nie można zapisać obrazu wynikowego: {exc}"
        ) from exc

    return {
        "message_bytes": length,
        "used_pixels": required_pixels,
        "start": start,
        "image_size": image.size,
    }


def extract_message(image_path, start, length):
    # Wczytujemy obraz w skali szarości.
    image = load_grayscale_image(image_path)

    # Pobieramy wartości wszystkich pikseli.
    pixels = list(image.getdata())

    # Obliczamy liczbę pikseli potrzebnych do odczytania wiadomości.
    required_pixels = length * 8

    # Sprawdzamy, czy wskazany zakres mieści się w obrazie.
    if start + required_pixels > len(pixels):
        raise SteganographyError(
            f"Brak wystarczającej liczby pikseli do odczytu. "
            f"Wymagane: {required_pixels}, "
            f"dostępne: {len(pixels) - start}."
        )

    # Odczytujemy najmniej znaczące bity kolejnych pikseli.
    message_bits = []

    for index in range(required_pixels):

        # Uwzględniamy przesunięcie początkowe.
        pixel_index = start + index

        # Pobieramy najmniej znaczący bit piksela.
        bit = _read_bit(pixels[pixel_index])

        message_bits.append(bit)

    # Zamieniamy odczytane bity na bajty.
    message_bytes = _bits_to_bytes(message_bits)

    # Dekodujemy bajty jako tekst UTF-8.
    try:
        message = message_bytes.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise SteganographyError(
            "Odczytane dane nie są poprawnym tekstem UTF-8. "
            "Sprawdź parametry start i length."
        ) from exc

    return message


def get_image_info(image_path):
    """Zwraca podstawowe informacje o obrazie i jego pojemności."""
    image = load_grayscale_image(image_path)

    return {
        "width": image.width,
        "height": image.height,
        "pixels": image.width * image.height,
        "capacity_bytes": image_capacity_bytes(image),
    }
