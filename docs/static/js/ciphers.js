"use strict";

/*
 * Client-side ports of the Python cipher modules in this repository.
 *
 * GitHub Pages can only serve static files, so the browser cannot call the
 * Flask API there. These functions intentionally keep the same inputs,
 * outputs, and error messages as the Python versions so a message encrypted
 * with one version can be decrypted with the other.
 */

const ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ";
const MAX_TEXT_LENGTH = 10000;
const MAX_KEY_LENGTH = 50000;

function isEnglishLetter(character) {
    return (
        (character >= "A" && character <= "Z") ||
        (character >= "a" && character <= "z")
    );
}

function wordsFromLettersOnly(text, cipherName) {
    if (typeof text !== "string" || !text.trim()) {
        throw new Error("Enter a message containing English letters.");
    }
    for (const character of text) {
        if (/\s/.test(character)) {
            continue;
        }
        if (!isEnglishLetter(character)) {
            throw new Error(`${cipherName} accepts English letters and spaces only.`);
        }
    }
    return text.toUpperCase().split(/\s+/).filter(Boolean);
}

/* ------------------------------------------------------------------ */
/* Fractionated Morse                                                  */
/* ------------------------------------------------------------------ */

const MORSE_CODES = {
    A: ".-", B: "-...", C: "-.-.", D: "-..", E: ".",
    F: "..-.", G: "--.", H: "....", I: "..", J: ".---",
    K: "-.-", L: ".-..", M: "--", N: "-.", O: "---",
    P: ".--.", Q: "--.-", R: ".-.", S: "...", T: "-",
    U: "..-", V: "...-", W: ".--", X: "-..-", Y: "-.--",
    Z: "--..",
};
const LETTERS_BY_MORSE = Object.fromEntries(
    Object.entries(MORSE_CODES).map(([letter, morse]) => [morse, letter])
);
const TRIGRAMS = [];
for (const first of ".-x") {
    for (const second of ".-x") {
        for (const third of ".-x") {
            const trigram = first + second + third;
            if (trigram !== "xxx") {
                TRIGRAMS.push(trigram);
            }
        }
    }
}

function verifyFractionatedKey(key) {
    if (typeof key !== "string") {
        throw new Error("Enter a 26-letter key alphabet.");
    }
    const keyUpper = key.toUpperCase();
    if (keyUpper.length !== 26) {
        throw new Error("Fractionated Morse key must contain 26 letters.");
    }
    for (const character of keyUpper) {
        if (character < "A" || character > "Z") {
            throw new Error("Fractionated Morse key can use English letters A-Z only.");
        }
    }
    for (const letter of ALPHABET) {
        if (keyUpper.split(letter).length - 1 !== 1) {
            throw new Error(
                "Use every letter A-Z once, such as QWERTYUIOPASDFGHJKLZXCVBNM."
            );
        }
    }
    return keyUpper;
}

const fractionated = {
    encrypt(text, key) {
        const keyUpper = verifyFractionatedKey(key);
        const trigramMap = {};
        TRIGRAMS.forEach((trigram, index) => {
            trigramMap[trigram] = keyUpper[index];
        });

        return wordsFromLettersOnly(text, "Fractionated Morse")
            .map((word) => {
                let morseStream = [...word]
                    .map((letter) => MORSE_CODES[letter])
                    .join("x");
                const padCount = (3 - (morseStream.length % 3)) % 3;
                morseStream += "x".repeat(padCount);

                let encoded = "";
                for (let start = 0; start < morseStream.length; start += 3) {
                    encoded += trigramMap[morseStream.slice(start, start + 3)];
                }
                return `${encoded}~${padCount}`;
            })
            .join("/");
    },

    decrypt(text, key) {
        const keyUpper = verifyFractionatedKey(key);
        if (typeof text !== "string" || !text.trim()) {
            throw new Error("Enter a Fractionated Morse ciphertext.");
        }
        const reverseMap = {};
        [...keyUpper].forEach((letter, index) => {
            reverseMap[letter] = TRIGRAMS[index];
        });

        return text
            .toUpperCase()
            .split("/")
            .map((rawWord) => {
                const cleaned = rawWord.trim();
                const tilde = cleaned.lastIndexOf("~");
                if (tilde === -1) {
                    throw new Error(
                        "Each ciphertext word needs a padding suffix, for example ABC~1."
                    );
                }
                const encoded = cleaned.slice(0, tilde);
                const padText = cleaned.slice(tilde + 1);
                if (!["0", "1", "2"].includes(padText)) {
                    throw new Error("Fractionated Morse padding must be 0, 1, or 2.");
                }
                const padCount = Number(padText);
                let morseStream = "";
                for (const character of encoded) {
                    if (!(character in reverseMap)) {
                        throw new Error("Ciphertext contains a character outside A-Z.");
                    }
                    morseStream += reverseMap[character];
                }
                if (padCount > morseStream.length) {
                    throw new Error("Fractionated Morse padding count is invalid.");
                }
                if (padCount > 0) {
                    morseStream = morseStream.slice(0, -padCount);
                }
                return morseStream
                    .split("x")
                    .map((token) => {
                        if (!(token in LETTERS_BY_MORSE)) {
                            throw new Error("Ciphertext contains an invalid Morse letter.");
                        }
                        return LETTERS_BY_MORSE[token];
                    })
                    .join("");
            })
            .join(" ");
    },
};

/* ------------------------------------------------------------------ */
/* Running Key                                                         */
/* ------------------------------------------------------------------ */

function englishLetters(text) {
    return [...text].filter(isEnglishLetter).map((c) => c.toUpperCase());
}

function runningKeyTransform(text, key, decrypting) {
    if (typeof key !== "string") {
        throw new Error("Running Key needs key containing english letters.");
    }
    const keyLetters = englishLetters(key);
    if (keyLetters.length === 0) {
        throw new Error("Running Key needs key containing English letters.");
    }
    const messageLetters = englishLetters(text);
    if (keyLetters.length < messageLetters.length) {
        throw new Error(
            `The running-key passage is too short. It needs at least ${messageLetters.length} English letters.`
        );
    }

    let keyPosition = 0;
    return [...text]
        .map((character) => {
            if (!isEnglishLetter(character)) {
                return character;
            }
            const messageNumber = character.toUpperCase().charCodeAt(0) - 65;
            const keyNumber = keyLetters[keyPosition].charCodeAt(0) - 65;
            keyPosition += 1;
            const resultNumber = decrypting
                ? (messageNumber - keyNumber + 26) % 26
                : (messageNumber + keyNumber) % 26;
            const base = character === character.toUpperCase() ? 65 : 97;
            return String.fromCharCode(base + resultNumber);
        })
        .join("");
}

const runningKey = {
    encrypt: (text, key) => runningKeyTransform(text, key, false),
    decrypt: (text, key) => runningKeyTransform(text, key, true),
};

/* ------------------------------------------------------------------ */
/* Nihilist                                                            */
/* ------------------------------------------------------------------ */

const ALPHABET_WITHOUT_J = "ABCDEFGHIKLMNOPQRSTUVWXYZ";

function checkNihilistKeyword(word, name) {
    if (!word) {
        throw new Error(`${name} cannot be empty.`);
    }
    const upper = word.toUpperCase();
    if (upper.length !== word.length) {
        throw new Error(`${name} must contain English letters only.`);
    }
    for (const letter of upper) {
        if (letter < "A" || letter > "Z") {
            throw new Error(`${name} must contain English letters only.`);
        }
    }
    return upper.replaceAll("J", "I");
}

function nihilistSetup(key) {
    if (typeof key !== "string" || key.split(",").length !== 2) {
        throw new Error("Use two words separated by a comma, such as ZEBRA,SECRET.");
    }
    const [rawKeyword, rawKeyWord] = key.split(",");
    const keyword = checkNihilistKeyword(rawKeyword.trim(), "Square keyword");
    const keyWord = checkNihilistKeyword(rawKeyWord.trim(), "Repeating key word");

    const letters = [];
    for (const letter of keyword + ALPHABET_WITHOUT_J) {
        if (!letters.includes(letter)) {
            letters.push(letter);
        }
    }
    const positions = {};
    letters.forEach((letter, index) => {
        positions[letter] = (Math.floor(index / 5) + 1) * 10 + (index % 5) + 1;
    });
    return {
        positions,
        keyValues: [...keyWord].map((letter) => positions[letter]),
    };
}

const nihilist = {
    encrypt(text, key) {
        const { positions, keyValues } = nihilistSetup(key);
        const words = wordsFromLettersOnly(text, "Nihilist Cipher").map((word) =>
            word.replaceAll("J", "I")
        );
        let keyIndex = 0;
        return words
            .map((word) =>
                [...word]
                    .map((letter) => {
                        const value =
                            positions[letter] + keyValues[keyIndex % keyValues.length];
                        keyIndex += 1;
                        return String(value);
                    })
                    .join(" ")
            )
            .join(" / ");
    },

    decrypt(text, key) {
        const { positions, keyValues } = nihilistSetup(key);
        if (typeof text !== "string" || !text.trim()) {
            throw new Error("Enter Nihilist ciphertext as numbers.");
        }
        const letterByNumber = Object.fromEntries(
            Object.entries(positions).map(([letter, number]) => [number, letter])
        );
        let keyIndex = 0;
        return text
            .trim()
            .split("/")
            .map((cipherWord) => {
                const numbers = cipherWord.split(/\s+/).filter(Boolean);
                if (numbers.length === 0) {
                    throw new Error("Ciphertext contains an empty word section.");
                }
                return numbers
                    .map((numberText) => {
                        if (!/^[0-9]+$/.test(numberText)) {
                            throw new Error(
                                "Ciphertext must contain numbers separated by spaces."
                            );
                        }
                        const plainNumber =
                            Number(numberText) - keyValues[keyIndex % keyValues.length];
                        keyIndex += 1;
                        if (!(plainNumber in letterByNumber)) {
                            throw new Error(
                                "Ciphertext number does not match the selected key."
                            );
                        }
                        return letterByNumber[plainNumber];
                    })
                    .join("");
            })
            .join(" ");
    },
};

/* ------------------------------------------------------------------ */
/* Bazeries (beginner-friendly group-reversal variant)                 */
/* ------------------------------------------------------------------ */

function bazeriesAlphabet(key) {
    if (typeof key !== "string" || !key.trim()) {
        throw new Error("Bazeries key must be a number such as 375.");
    }
    const number = key.trim();
    for (const digit of number) {
        if (digit < "1" || digit > "9") {
            throw new Error("Bazeries key can use digits 1-9 only; do not use zero.");
        }
    }

    let cipherAlphabet = "";
    let position = 0;
    let keyPosition = 0;
    while (position < ALPHABET.length) {
        const groupSize = Number(number[keyPosition % number.length]);
        const group = ALPHABET.slice(position, position + groupSize);
        cipherAlphabet += [...group].reverse().join("");
        position += groupSize;
        keyPosition += 1;
    }
    return cipherAlphabet;
}

const bazeries = {
    encrypt(text, key) {
        const cipherAlphabet = bazeriesAlphabet(key);
        return [...text]
            .map((character) => {
                if (character >= "A" && character <= "Z") {
                    return cipherAlphabet[character.charCodeAt(0) - 65];
                }
                if (character >= "a" && character <= "z") {
                    return cipherAlphabet[character.charCodeAt(0) - 97].toLowerCase();
                }
                return character;
            })
            .join("");
    },

    decrypt(text, key) {
        const cipherAlphabet = bazeriesAlphabet(key);
        return [...text]
            .map((character) => {
                if (character >= "A" && character <= "Z") {
                    return ALPHABET[cipherAlphabet.indexOf(character)];
                }
                if (character >= "a" && character <= "z") {
                    return ALPHABET[
                        cipherAlphabet.indexOf(character.toUpperCase())
                    ].toLowerCase();
                }
                return character;
            })
            .join("");
    },
};

/* ------------------------------------------------------------------ */
/* Homophonic Substitution                                             */
/*                                                                     */
/* The symbol table is built with Python's random.Random(seed).shuffle */
/* so existing ciphertexts keep working. Python uses MT19937 seeded   */
/* with init_by_array, and shuffle() picks j with _randbelow(i + 1).  */
/* Both are reproduced below.                                          */
/* ------------------------------------------------------------------ */

const HOMOPHONE_COUNTS = [
    7, 2, 3, 4, 12, 2, 2, 6, 7, 1, 1, 4, 2,
    7, 7, 2, 1, 6, 6, 8, 3, 1, 2, 1, 2, 1,
];

class PythonRandom {
    constructor(seed) {
        this.state = new Array(624);
        this.index = 625;
        // Python splits the (non-negative) integer seed into 32-bit words,
        // least significant first, and passes them to init_by_array.
        let remaining = BigInt(seed);
        const key = [];
        if (remaining === 0n) {
            key.push(0);
        }
        while (remaining > 0n) {
            key.push(Number(remaining & 0xffffffffn));
            remaining >>= 32n;
        }
        this.initByArray(key);
    }

    initGenrand(seed) {
        this.state[0] = seed >>> 0;
        for (let i = 1; i < 624; i += 1) {
            const previous = this.state[i - 1];
            this.state[i] =
                (Math.imul(1812433253, previous ^ (previous >>> 30)) + i) >>> 0;
        }
        this.index = 624;
    }

    initByArray(key) {
        this.initGenrand(19650218);
        let i = 1;
        let j = 0;
        let k = Math.max(624, key.length);
        for (; k > 0; k -= 1) {
            const previous = this.state[i - 1];
            this.state[i] =
                ((this.state[i] ^
                    Math.imul(previous ^ (previous >>> 30), 1664525)) +
                    key[j] +
                    j) >>>
                0;
            i += 1;
            j += 1;
            if (i >= 624) {
                this.state[0] = this.state[623];
                i = 1;
            }
            if (j >= key.length) {
                j = 0;
            }
        }
        for (k = 623; k > 0; k -= 1) {
            const previous = this.state[i - 1];
            this.state[i] =
                ((this.state[i] ^
                    Math.imul(previous ^ (previous >>> 30), 1566083941)) -
                    i) >>>
                0;
            i += 1;
            if (i >= 624) {
                this.state[0] = this.state[623];
                i = 1;
            }
        }
        this.state[0] = 0x80000000;
    }

    nextInt32() {
        if (this.index >= 624) {
            const mag01 = [0, 0x9908b0df];
            let i;
            for (i = 0; i < 227; i += 1) {
                const y =
                    (this.state[i] & 0x80000000) | (this.state[i + 1] & 0x7fffffff);
                this.state[i] =
                    (this.state[i + 397] ^ (y >>> 1) ^ mag01[y & 1]) >>> 0;
            }
            for (; i < 623; i += 1) {
                const y =
                    (this.state[i] & 0x80000000) | (this.state[i + 1] & 0x7fffffff);
                this.state[i] =
                    (this.state[i - 227] ^ (y >>> 1) ^ mag01[y & 1]) >>> 0;
            }
            const y =
                (this.state[623] & 0x80000000) | (this.state[0] & 0x7fffffff);
            this.state[623] =
                (this.state[396] ^ (y >>> 1) ^ mag01[y & 1]) >>> 0;
            this.index = 0;
        }

        let y = this.state[this.index];
        this.index += 1;
        y ^= y >>> 11;
        y ^= (y << 7) & 0x9d2c5680;
        y ^= (y << 15) & 0xefc60000;
        y ^= y >>> 18;
        return y >>> 0;
    }

    randBelow(limit) {
        // Python's _randbelow_with_getrandbits.
        const bits = limit.toString(2).length;
        let value = this.nextInt32() >>> (32 - bits);
        while (value >= limit) {
            value = this.nextInt32() >>> (32 - bits);
        }
        return value;
    }

    shuffle(items) {
        for (let i = items.length - 1; i > 0; i -= 1) {
            const j = this.randBelow(i + 1);
            [items[i], items[j]] = [items[j], items[i]];
        }
        return items;
    }
}

function readHomophonicKey(key) {
    if (typeof key !== "string" || !key.trim()) {
        throw new Error("Enter a valid numeric key.");
    }
    const keyText = key.trim();
    if (keyText.length > 10) {
        throw new Error("Key must contain maximum 10 digits.");
    }
    if (!/^[0-9]+$/.test(keyText)) {
        throw new Error("Key must contain numbers only.");
    }
    return keyText;
}

function homophonicTable(seedText) {
    const symbols = Array.from({ length: 100 }, (_, number) =>
        String(number).padStart(2, "0")
    );
    new PythonRandom(seedText).shuffle(symbols);

    const symbolsForLetters = {};
    const lettersForSymbols = {};
    let position = 0;
    [...ALPHABET].forEach((letter, index) => {
        const assigned = symbols.slice(position, position + HOMOPHONE_COUNTS[index]);
        symbolsForLetters[letter] = assigned;
        assigned.forEach((symbol) => {
            lettersForSymbols[symbol] = letter;
        });
        position += HOMOPHONE_COUNTS[index];
    });
    return { symbolsForLetters, lettersForSymbols };
}

function randomIndex(length) {
    if (typeof crypto !== "undefined" && crypto.getRandomValues) {
        const values = new Uint32Array(1);
        crypto.getRandomValues(values);
        return values[0] % length;
    }
    return Math.floor(Math.random() * length);
}

const homophonic = {
    encrypt(text, key) {
        const { symbolsForLetters } = homophonicTable(readHomophonicKey(key));
        let words;
        try {
            words = wordsFromLettersOnly(text, "Homophonic Substitution");
        } catch (error) {
            if (error.message.includes("accepts English letters")) {
                throw new Error("Only English letters are allowed.");
            }
            throw error;
        }
        return words
            .map((word) =>
                [...word]
                    .map((letter) => {
                        const options = symbolsForLetters[letter];
                        return options[randomIndex(options.length)];
                    })
                    .join(" ")
            )
            .join(" / ");
    },

    decrypt(text, key) {
        const { lettersForSymbols } = homophonicTable(readHomophonicKey(key));
        if (typeof text !== "string" || !text.trim()) {
            throw new Error("Enter valid ciphertext.");
        }
        return text
            .trim()
            .split("/")
            .map((encryptedWord) => {
                const symbols = encryptedWord.split(/\s+/).filter(Boolean);
                if (symbols.length === 0) {
                    throw new Error("Empty word section found.");
                }
                return symbols
                    .map((symbol) => {
                        if (symbol.length !== 2) {
                            throw new Error("Each symbol must contain two digits.");
                        }
                        if (!/^[0-9]+$/.test(symbol)) {
                            throw new Error("Only digits are allowed.");
                        }
                        if (!(symbol in lettersForSymbols)) {
                            throw new Error("Invalid symbol for this key.");
                        }
                        return lettersForSymbols[symbol];
                    })
                    .join("");
            })
            .join(" ");
    },
};

/* ------------------------------------------------------------------ */

const CIPHERS = {
    fractionated,
    "running-key": runningKey,
    nihilist,
    bazeries,
    homophonic,
};

function runCipher(action, algorithm, text, key) {
    if (action !== "encrypt" && action !== "decrypt") {
        throw new Error("Choose Encrypt or Decrypt.");
    }
    if (typeof algorithm !== "string" || !(algorithm in CIPHERS)) {
        throw new Error("Choose one of the listed ciphers.");
    }
    if (typeof text !== "string" || !text.trim()) {
        throw new Error("Enter some text before continuing.");
    }
    if (text.length > MAX_TEXT_LENGTH) {
        throw new Error("Text must be 10,000 characters or fewer.");
    }
    if (typeof key !== "string") {
        throw new Error("The key must be entered as text.");
    }
    if (key.length > MAX_KEY_LENGTH) {
        throw new Error("Key must be 50,000 characters or fewer.");
    }
    return CIPHERS[algorithm][action](text, key);
}

const CipherBuilding = { CIPHERS, runCipher, PythonRandom, homophonicTable };

if (typeof module !== "undefined" && module.exports) {
    module.exports = CipherBuilding;
}
if (typeof window !== "undefined") {
    window.CipherBuilding = CipherBuilding;
}
