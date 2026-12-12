import unittest

from app import CIPHERS, app


class CipherAppTests(unittest.TestCase):
    def setUp(self):
        app.config["TESTING"] = True
        self.client = app.test_client()

    def encrypt(self, algorithm, text, key):
        return self.client.post(
            "/api/cipher",
            json={
                "action": "encrypt",
                "algorithm": algorithm,
                "text": text,
                "key": key,
            },
        )

    def decrypt(self, algorithm, text, key):
        return self.client.post(
            "/api/cipher",
            json={
                "action": "decrypt",
                "algorithm": algorithm,
                "text": text,
                "key": key,
            },
        )

    def test_home_and_static_files_load(self):
        self.assertEqual(self.client.get("/").status_code, 200)
        health_response = self.client.get("/healthz")
        self.assertEqual(health_response.status_code, 200)
        self.assertEqual(health_response.get_json(), {"status": "ok"})

        css_response = self.client.get("/static/css/styles.css")
        self.assertEqual(css_response.status_code, 200)
        css_response.close()

        js_response = self.client.get("/static/js/app.js")
        self.assertEqual(js_response.status_code, 200)
        js_response.close()

    def test_cipher_registry_has_five_algorithms(self):
        self.assertEqual(
            set(CIPHERS),
            {"fractionated", "running-key", "nihilist", "bazeries", "homophonic"},
        )

    def test_all_ciphers_encrypt_and_decrypt(self):
        examples = [
            (
                "fractionated",
                "MEET AT DAWN",
                "QWERTYUIOPASDFGHJKLZXCVBNM",
                "MEET AT DAWN",
            ),
            (
                "running-key",
                "Hello, world!",
                "THE QUICK BROWN FOX JUMPS OVER THE LAZY DOG",
                "Hello, world!",
            ),
            ("nihilist", "ATTACK AT DAWN", "ZEBRA,SECRET", "ATTACK AT DAWN"),
            ("nihilist", "JIG", "ZEBRA,SECRET", "IIG"),
            ("bazeries", "Hello, world!", "375", "Hello, world!"),
            ("homophonic", "HELLO WORLD", "42", "HELLO WORLD"),
        ]

        for algorithm, plain_text, key, expected_plain_text in examples:
            with self.subTest(algorithm=algorithm, plain_text=plain_text):
                encrypted = self.encrypt(algorithm, plain_text, key)
                self.assertEqual(encrypted.status_code, 200)
                cipher_text = encrypted.get_json()["result"]

                decrypted = self.decrypt(algorithm, cipher_text, key)
                self.assertEqual(decrypted.status_code, 200)
                self.assertEqual(
                    decrypted.get_json()["result"], expected_plain_text
                )

    def test_invalid_requests_return_json_errors(self):
        invalid_requests = [
            {"action": "unknown", "algorithm": "bazeries", "text": "ABC", "key": "3"},
            {"action": "encrypt", "algorithm": "unknown", "text": "ABC", "key": "3"},
            {"action": "encrypt", "algorithm": "bazeries", "text": "  ", "key": "3"},
            {"action": "encrypt", "algorithm": "running-key", "text": "HELLO", "key": "A"},
            {
                "action": "encrypt",
                "algorithm": "fractionated",
                "text": "HELLO!",
                "key": "QWERTYUIOPASDFGHJKLZXCVBNM",
            },
            {"action": "encrypt", "algorithm": "nihilist", "text": "HELLO", "key": "ZEBRA"},
            {"action": "encrypt", "algorithm": "bazeries", "text": "HELLO", "key": "10"},
            {"action": "encrypt", "algorithm": "homophonic", "text": "HELLO", "key": "seed"},
        ]

        for request_data in invalid_requests:
            with self.subTest(request_data=request_data):
                response = self.client.post("/api/cipher", json=request_data)
                self.assertEqual(response.status_code, 400)
                self.assertIn("error", response.get_json())

    def test_non_json_request_returns_json_error(self):
        response = self.client.post(
            "/api/cipher",
            data="this is not json",
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn("error", response.get_json())

    def test_large_text_and_keys_are_rejected(self):
        long_text = self.encrypt("bazeries", "A" * 10_001, "3")
        self.assertEqual(long_text.status_code, 400)

        long_key = self.encrypt("running-key", "A", "A" * 50_001)
        self.assertEqual(long_key.status_code, 400)

    def test_oversized_request_body_returns_json_413(self):
        response = self.client.post(
            "/api/cipher",
            data='{"text":"' + ("A" * (256 * 1024)) + '"}',
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 413)
        self.assertIn("error", response.get_json())

    def test_security_and_cache_headers(self):
        page = self.client.get("/")
        page_html = page.get_data(as_text=True)
        self.assertIn('id="key"', page_html)
        self.assertNotIn('id="key-hint"', page_html)
        self.assertEqual(page.headers["X-Content-Type-Options"], "nosniff")
        self.assertEqual(page.headers["X-Frame-Options"], "DENY")
        self.assertIn("frame-ancestors 'none'", page.headers["Content-Security-Policy"])

        response = self.encrypt("bazeries", "HELLO", "375")
        self.assertEqual(response.headers["Cache-Control"], "no-store")


if __name__ == "__main__":
    unittest.main()
