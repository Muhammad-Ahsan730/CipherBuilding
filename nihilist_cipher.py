# Alphabet without J (25 letters)
ALPHABET_WITHOUT_J = "ABCDEFGHIKLMNOPQRSTUVWXYZ"


# Check keyword and convert it into uppercase
def check_keyword(word, name):
    if not word:
        raise ValueError(name + " cannot be empty.")
    upper_word = word.upper()
    if len(upper_word) != len(word):
        raise ValueError(name + " must contain English letters only.")
    for letter in upper_word:
        if letter < "A" or letter > "Z":
            raise ValueError(name + " must contain English letters only.")
    # Replace J with I
    return upper_word.replace("J", "I")


# Read and separate both encryption keys
def get_keys(key):
    if not isinstance(key, str):
        raise ValueError("Use two words separated by a comma, such as ZEBRA,SECRET.")
    key_parts = key.split(",")
    if len(key_parts) != 2:
        raise ValueError("Use two words separated by a comma, such as ZEBRA,SECRET.")
    keyword = check_keyword(key_parts[0].strip(), "Square keyword")
    key_word = check_keyword(key_parts[1].strip(), "Repeating key word")
    return keyword, key_word


# Create a 5x5 letter square
def create_square(keyword):
    letters = []
    all_letters = keyword + ALPHABET_WITHOUT_J
    # Remove duplicate letters
    for letter in all_letters:
        if letter not in letters:
            letters.append(letter)
    # Assign coordinates to letters
    positions = {}
    index = 0
    for row in range(1, 6):
        for column in range(1, 6):
            letter = letters[index]
            positions[letter] = row * 10 + column
            index += 1
    return positions


# Prepare and check the original message
def prepare_text(text):
    if not isinstance(text, str) or not text.strip():
        raise ValueError("Enter a message containing English letters.")
    # Allow English letters and spaces only
    for character in text:
        if character.isspace():
            continue
        if character < "A" or character > "Z":
            if character < "a" or character > "z":
                raise ValueError("Nihilist Cipher accepts English letters and spaces only.")
    # Convert to uppercase and replace J with I
    return text.upper().replace("J", "I").split()


# Encrypt the original message
def encrypt(text, key):
    keyword, key_word = get_keys(key)
    positions = create_square(keyword)
    # Convert keyletters into coordinates
    key_values = []
    for letter in key_word:
        key_values.append(positions[letter])
    cipher_words = []
    key_index = 0
    # Process every word
    for word in prepare_text(text):
        cipher_numbers = []
        for letter in word:
            # Get plaintext letter coordinate
            plain_number = positions[letter]
            # Get repeating key coordinate
            key_number = key_values[key_index % len(key_values)]
            # Add plaintext and key coordinates
            cipher_number = plain_number + key_number
            cipher_numbers.append(str(cipher_number))
            key_index += 1
        cipher_words.append(" ".join(cipher_numbers))
    # Return encrypted numbers
    return " / ".join(cipher_words)


# Decrypt the encrypted message
def decrypt(text, key):
    keyword, key_word = get_keys(key)
    positions = create_square(keyword)
    # Create reverse dictionary for decryption
    letter_by_number = {}
    for letter in positions:
        number = positions[letter]
        letter_by_number[number] = letter
    # Convet repeating key into coordinates
    key_values = []
    for letter in key_word:
        key_values.append(positions[letter])

    if not isinstance(text, str) or not text.strip():
        raise ValueError("Enter Nihilist ciphertext as numbers.")

    # Separate encrypted words
    cipher_words = text.strip().split("/")
    decrypted_words = []
    key_index = 0
    for cipher_word in cipher_words:
        number_words = cipher_word.split()
        if len(number_words) == 0:
            raise ValueError("Ciphertext contains an empty word section.")
        plain_word = ""
        for number_text in number_words:
            # Check that ciphertext contains digits only
            for character in number_text:
                if character < "0" or character > "9":
                    raise ValueError("Ciphertext must contain numbers separated by spaces.")
            # Convert ciphertext number into integer
            cipher_number = int(number_text)
            # Get the matching key coordinate
            key_number = key_values[key_index % len(key_values)]
            # Subtract key coordinate from ciphertext
            plain_number = cipher_number - key_number
            if plain_number not in letter_by_number:
                raise ValueError("Ciphertext number does not match the selected key.")
            # Convert coordinate back into a letter
            plain_word += letter_by_number[plain_number]
            key_index += 1
        decrypted_words.append(plain_word)

    # Join decrypted words
    return " ".join(decrypted_words)
    