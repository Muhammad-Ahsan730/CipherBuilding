# Standard Morse code mapping for English letters A through Z
MORSE_CODES = {
    "A": ".-", "B": "-...", "C": "-.-.", "D": "-..", "E": ".",
    "F": "..-.", "G": "--.", "H": "....", "I": "..", "J": ".---",
    "K": "-.-", "L": ".-..", "M": "--", "N": "-.", "O": "---",
    "P": ".--.", "Q": "--.-", "R": ".-.", "S": "...", "T": "-",
    "U": "..-", "V": "...-", "W": ".--", "X": "-..-", "Y": "-.--",
    "Z": "--..",
}

# Reverse lookup dictionary to convert Morse sequences back into letters
LETTERS_BY_MORSE = {}
for ch in MORSE_CODES:
    morse_seq = MORSE_CODES[ch]
    LETTERS_BY_MORSE[morse_seq] = ch

# Generate all 3-symbol trigrams over dots, dashes, and separator "x".
# Exclude "xxx" so 26 trigrams remain for letters A-Z.
TRIGRAMS = []
MORSE_SYMBOLS = ".-x"
for sym_one in MORSE_SYMBOLS:
    for sym_two in MORSE_SYMBOLS:
        for sym_three in MORSE_SYMBOLS:
            trigram_seq = sym_one + sym_two + sym_three
            if trigram_seq != "xxx":
                TRIGRAMS.append(trigram_seq)


def verify_key_alphabet(key):
    """Ensure key is a 26-letter string containing each letter A-Z once."""
    if not isinstance(key, str):
        raise ValueError("Enter a 26-letter key alphabet.")

    key_upper = key.upper()
    if len(key_upper) != 26:
        raise ValueError("Fractionated Morse key must contain 26 letters.")

    for ch in key_upper:
        if ch < "A" or ch > "Z":
            raise ValueError("Fractionated Morse key can use English letters A-Z only.")

    for ch in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":
        if key_upper.count(ch) != 1:
            raise ValueError(
                "Use every letter A-Z once, such as QWERTYUIOPASDFGHJKLZXCVBNM."
            )

    return key_upper


def extract_words(text):
    """Validate plaintext input and return uppercase words split by whitespace."""
    if not isinstance(text, str) or not text.strip():
        raise ValueError("Enter a message containing English letters.")

    for char in text:
        if char.isspace():
            continue
        if char < "A" or char > "Z":
            if char < "a" or char > "z":
                raise ValueError(
                    "Fractionated Morse accepts English letters and spaces only."
                )

    return text.upper().split()


def encrypt(text, key):
    """Encrypt plaintext into Fractionated Morse ciphertext words separated by '/'."""
    key_upper = verify_key_alphabet(key)

    # Pair each 3-symbol trigram with its matching letter in the key alphabet
    trigram_map = {}
    for idx in range(26):
        trigram_map[TRIGRAMS[idx]] = key_upper[idx]

    cipher_words = []
    words = extract_words(text)

    for word in words:
        # Insert "x" between Morse codes of neighboring letters in a word
        morse_stream = ""
        for idx in range(len(word)):
            ch = word[idx]
            morse_stream += MORSE_CODES[ch]
            if idx < len(word) - 1:
                morse_stream += "x"

        # Pad trailing "x" symbols so the stream length is a multiple of 3
        pad_count = (3 - len(morse_stream) % 3) % 3
        morse_stream += "x" * pad_count

        encoded_word = ""
        for start in range(0, len(morse_stream), 3):
            trigram_seq = morse_stream[start:start + 3]
            encoded_word += trigram_map[trigram_seq]

        # Append padding count so decryption strips only added "x" symbols
        cipher_words.append(encoded_word + "~" + str(pad_count))

    # Join encrypted words with "/" to preserve word spacing
    return "/".join(cipher_words)


def decrypt(text, key):
    """Decrypt Fractionated Morse ciphertext back into space-separated words."""
    key_upper = verify_key_alphabet(key)
    if not isinstance(text, str) or not text.strip():
        raise ValueError("Enter a Fractionated Morse ciphertext.")

    # Reverse the key table so each ciphertext letter maps back to its trigram
    reverse_trigram_map = {}
    for idx in range(26):
        reverse_trigram_map[key_upper[idx]] = TRIGRAMS[idx]

    plain_words = []
    cipher_words = text.upper().split("/")

    for raw_word in cipher_words:
        cleaned_word = raw_word.strip()
        if "~" not in cleaned_word:
            raise ValueError(
                "Each ciphertext word needs a padding suffix, for example ABC~1."
            )

        parts = cleaned_word.rsplit("~", 1)
        encoded_word = parts[0]
        pad_text = parts[1]
        if pad_text not in ("0", "1", "2"):
            raise ValueError("Fractionated Morse padding must be 0, 1, or 2.")

        pad_count = int(pad_text)
        morse_stream = ""
        for ch in encoded_word:
            if ch not in reverse_trigram_map:
                raise ValueError("Ciphertext contains a character outside A-Z.")
            morse_stream += reverse_trigram_map[ch]

        if pad_count > len(morse_stream):
            raise ValueError("Fractionated Morse padding count is invalid.")
        if pad_count > 0:
            morse_stream = morse_stream[:-pad_count]

        # Split stream on "x" separators and map each Morse token back to a letter
        morse_letters = morse_stream.split("x")
        plain_word = ""
        for morse_token in morse_letters:
            if morse_token not in LETTERS_BY_MORSE:
                raise ValueError("Ciphertext contains an invalid Morse letter.")
            plain_word += LETTERS_BY_MORSE[morse_token]

        plain_words.append(plain_word)

    return " ".join(plain_words)

