import random
# All English alphabets
ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
# Number of symbols assigned to each alphabet
# Common letters have more symbols than rare letters
HOMOPHONE_COUNTS = [
    7, 2, 3, 4, 12, 2, 2, 6, 7, 1, 1, 4, 2,
    7, 7, 2, 1, 6, 6, 8, 3, 1, 2, 1, 2, 1
]


# Function to check and convert the key into a number
def read_key(encryption_key):
    if not isinstance(encryption_key, str) or not encryption_key.strip():
        raise ValueError("Enter a valid numeric key.")
    key_text = encryption_key.strip()
    if len(key_text) > 10:
        raise ValueError("Key must contain maximum 10 digits.")
    for digit in key_text:
        if digit < "0" or digit > "9":
            raise ValueError("Key must contain numbers only.")
    return int(key_text)


# Function to create the symbol table
def make_symbol_table(seed_value):
    # Generate symbols from 00 to 99
    all_symbols = []
    for number in range(100):
        if number < 10:
            all_symbols.append("0" + str(number))
        else:
            all_symbols.append(str(number))
    # Shuffle symbols using the encryption key
    random_generator = random.Random(seed_value)
    random_generator.shuffle(all_symbols)
    # Dictionary for encryption and decrypion
    symbols_for_letters = {}
    letters_for_symbols = {}
    symbol_position = 0
    # Assign symbols to each alphabet
    for letter_position in range(26):
        current_letter = ALPHABET[letter_position]
        total_symbols = HOMOPHONE_COUNTS[letter_position]

        assigned_symbols = []
        for count in range(total_symbols):
            selected_symbol = all_symbols[symbol_position]
            assigned_symbols.append(selected_symbol)
            letters_for_symbols[selected_symbol] = current_letter
            symbol_position += 1
        symbols_for_letters[current_letter] = assigned_symbols
    return symbols_for_letters, letters_for_symbols


# Function to validate and prepare the input message
def read_message(plain_text):
    if not isinstance(plain_text, str) or not plain_text.strip():
        raise ValueError("Enter a message containing English letters.")
    for character in plain_text:
        if character.isspace():
            continue
        if character < "A" or character > "Z":
            if character < "a" or character > "z":
                raise ValueError("Only English letters are allowed.")
    return plain_text.upper().split()


# Function to encrypt the message
def encrypt(plain_text, encryption_key):
    seed_value = read_key(encryption_key)
    symbols_for_letters, _ = make_symbol_table(seed_value)
    # Randomly select a symbol for each letter
    random_selector = random.SystemRandom()
    encrypted_words = []
    for current_word in read_message(plain_text):
        encrypted_symbols = []
        for current_letter in current_word:
            possible_symbols = symbols_for_letters[current_letter]
            selected_position = random_selector.randrange(
                len(possible_symbols)
            )
            selected_symbol = possible_symbols[selected_position]
            encrypted_symbols.append(selected_symbol)
        encrypted_words.append(" ".join(encrypted_symbols))
    # Separate words using slashes
    return " / ".join(encrypted_words)


# Function to decrypt the encrypted message
def decrypt(cipher_text, encryption_key):
    seed_value = read_key(encryption_key)
    _, letters_for_symbols = make_symbol_table(seed_value)
    if not isinstance(cipher_text, str) or not cipher_text.strip():
        raise ValueError("Enter valid ciphertext.")
    encrypted_words = cipher_text.strip().split("/")
    decrypted_words = []
    for encrypted_word in encrypted_words:
        symbol_list = encrypted_word.split()
        if len(symbol_list) == 0:
            raise ValueError("Empty word section found.")
        decrypted_word = ""
        for current_symbol in symbol_list:
            # Check symbol length
            if len(current_symbol) != 2:
                raise ValueError("Each symbol must contain two digits.")
            # Check that symbols contain digits only
            for digit in current_symbol:
                if digit < "0" or digit > "9":
                    raise ValueError("Only digits are allowed.")
            # Convert symbol back into alphabet
            if current_symbol not in letters_for_symbols:
                raise ValueError("Invalid symbol for this key.")
            decrypted_letter = letters_for_symbols[current_symbol]
            decrypted_word += decrypted_letter
        decrypted_words.append(decrypted_word)

    return " ".join(decrypted_words)

