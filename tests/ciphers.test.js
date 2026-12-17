"use strict";

// Run with: node --test tests/ciphers.test.js
// Expected values below were produced by the Python cipher modules, so
// these tests pin the browser port to the Python behavior.

const test = require("node:test");
const assert = require("node:assert/strict");
const { runCipher, homophonicTable } = require("../static/js/ciphers.js");

test("deterministic ciphers match the Python output", () => {
    assert.equal(
        runCipher("encrypt", "fractionated", "MEET AT DAWN", "QWERTYUIOPASDFGHJKLZXCVBNM"),
        "GUB~1/YK~2/PZZJO~2"
    );
    assert.equal(
        runCipher(
            "encrypt",
            "running-key",
            "Hello, world!",
            "THE QUICK BROWN FOX JUMPS OVER THE LAZY DOG"
        ),
        "Alpbi, eqbmu!"
    );
    assert.equal(
        runCipher("encrypt", "nihilist", "ATTACK AT DAWN", "ZEBRA,SECRET"),
        "59 57 66 29 33 77 / 59 57 / 43 29 65 80"
    );
    assert.equal(runCipher("encrypt", "bazeries", "Hello, world!", "375"), "Finnk, ukpnj!");
});

test("all ciphers round-trip", () => {
    const examples = [
        ["fractionated", "MEET AT DAWN", "QWERTYUIOPASDFGHJKLZXCVBNM", "MEET AT DAWN"],
        [
            "running-key",
            "Hello, world!",
            "THE QUICK BROWN FOX JUMPS OVER THE LAZY DOG",
            "Hello, world!",
        ],
        ["nihilist", "ATTACK AT DAWN", "ZEBRA,SECRET", "ATTACK AT DAWN"],
        ["nihilist", "JIG", "ZEBRA,SECRET", "IIG"],
        ["bazeries", "Hello, world!", "375", "Hello, world!"],
        ["homophonic", "HELLO WORLD", "42", "HELLO WORLD"],
    ];
    for (const [algorithm, plain, key, expected] of examples) {
        const cipherText = runCipher("encrypt", algorithm, plain, key);
        assert.equal(runCipher("decrypt", algorithm, cipherText, key), expected, algorithm);
    }
});

test("homophonic table matches Python random.Random(seed).shuffle", () => {
    assert.deepEqual(homophonicTable("42").symbolsForLetters.A, [
        "42", "41", "91", "09", "65", "50", "01",
    ]);
    assert.deepEqual(homophonicTable("0").symbolsForLetters.E, [
        "47", "87", "78", "66", "19", "06", "24", "10", "59", "30", "22", "29",
    ]);
    // Ciphertext produced by the Python version decrypts in the browser.
    assert.equal(
        runCipher("decrypt", "homophonic", "59 48 60 60 24 / 31 24 00 60 55", "42"),
        "HELLO WORLD"
    );
});

test("invalid input raises the same errors as the Python version", () => {
    assert.throws(
        () => runCipher("encrypt", "fractionated", "HELLO!", "QWERTYUIOPASDFGHJKLZXCVBNM"),
        /accepts English letters and spaces only/
    );
    assert.throws(
        () => runCipher("encrypt", "running-key", "HELLO", "A"),
        /passage is too short/
    );
    assert.throws(
        () => runCipher("encrypt", "nihilist", "HELLO", "ZEBRA"),
        /two words separated by a comma/
    );
    assert.throws(() => runCipher("encrypt", "bazeries", "HELLO", "10"), /digits 1-9 only/);
    assert.throws(
        () => runCipher("encrypt", "homophonic", "HELLO", "seed"),
        /numbers only/
    );
    assert.throws(() => runCipher("encrypt", "bazeries", "A".repeat(10001), "3"), /10,000/);
});
