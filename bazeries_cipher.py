"""Beginner-friendly Bazeries variant based on reversing alphabet groups."""


ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"


def _read_key(key):
    """Check that the key contains one or more digits from 1 through 9."""
    if not isinstance(key, str) or not key.strip():
        raise ValueError("Bazeries key must be a number such as 375.")

    number = key.strip()
    for digit in number:
        if digit < "1" or digit > "9":
            raise ValueError("Bazeries key can use digits 1-9 only; do not use zero.")

    return number


def _make_cipher_alphabet(number):
    """Reverse alphabet groups whose sizes follow the key digits."""
    cipher_alphabet = ""
    alphabet_position = 0
    key_position = 0

    while alphabet_position < len(ALPHABET):
        # Reuse the key digits from the beginning when we reach its end.
        digit_position = key_position % len(number)
        group_size = int(number[digit_position])

        group = ALPHABET[alphabet_position:alphabet_position + group_size]
        # Write this group's letters in reverse order.
        for letter_position in range(len(group) - 1, -1, -1):
            cipher_alphabet += group[letter_position]

        alphabet_position += group_size
        key_position += 1

    return cipher_alphabet


def encrypt(text, key):
    """Replace each letter using the alphabet made from reversed groups."""
    number = _read_key(key)
    cipher_alphabet = _make_cipher_alphabet(number)
    result = ""

    for character in text:
        if "A" <= character <= "Z":
            letter_position = ord(character) - ord("A")
            result += cipher_alphabet[letter_position]
        elif "a" <= character <= "z":
            letter_position = ord(character) - ord("a")
            result += cipher_alphabet[letter_position].lower()
        else:
            # Keep spaces, punctuation, and numbers as they are.
            result += character

    return result


def decrypt(text, key):
    """Find each cipher letter's position and restore the original letter."""
    number = _read_key(key)
    cipher_alphabet = _make_cipher_alphabet(number)
    result = ""

    for character in text:
        if "A" <= character <= "Z":
            cipher_position = cipher_alphabet.index(character)
            result += ALPHABET[cipher_position]
        elif "a" <= character <= "z":
            cipher_position = cipher_alphabet.index(character.upper())
            result += ALPHABET[cipher_position].lower()
        else:
            result += character

    return result
