def get_eng_letter(txt):
    letters = []
    for char in txt:
        if "A"<=char<="Z":
            letters.append(char)
        elif "a" <=char<= "z":
            letters.append(char.upper())
    return letters


def get_key_letter(txt, key):
    if not isinstance(key, str):
        raise ValueError("Running Key needs key containing english letters.")
    key_letter=get_eng_letter(key)
    if len(key_letter) == 0:
        raise ValueError("Running Key needs key containing English letters.")

    msg_letter=get_eng_letter(txt)
    if len(key_letter)<len(msg_letter):
        raise ValueError(
            "The running-key passage is too short. It needs at least "
            + str(len(msg_letter))
            + " English letters."
        )
    return key_letter


def chng_txt(txt, key, decrypting):
    key_letter= get_key_letter(txt, key)
    output = []
    key_position=0
    for char in txt:
        if "A"<=char<= "Z" or "a" <=char<= "z":
            # Convert letters to numbers: A=0, B=1, ..., Z=25.
            msg_num=ord(char.upper())-ord("A")
            key_num= ord(key_letter[key_position])-ord("A")
            if decrypting:
                # Decryption reverses encryption by subtracting the key number.
                result_num= (msg_num - key_num)%26
            else:
                # Encryption adds the key number. Modulo 26 wraps after Z.
                result_num=(msg_num+key_num) % 26
            # Put the result back in the same letter case as the input.
            if char.isupper():
                output.append(chr(ord("A") + result_num))
            else:
                output.append(chr(ord("a") + result_num))
            # Spaces and punctuation do not use up a key letter.
            key_position += 1
        else:
            output.append(char)
    return "".join(output)


def encrypt(txt, key):
    """Encrypt by adding successive key and mod 26"""
    return chng_txt(txt, key, decrypting=False)


def decrypt(txt, key):
    """Decrypt by subtracting successive key and mod 26"""
    return chng_txt(txt, key, decrypting=True)

