import importlib.util
import unittest
import tempfile
from pathlib import Path


spec = importlib.util.spec_from_file_location(
    "cybershield_encryptor",
    Path(__file__).with_name("cybershield_encryptor.py"),
)
cybershield = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cybershield)

from cybershield_core import (
    aes_decrypt_file,
    aes_encrypt_file,
    analyze_password,
    complexity_score,
    estimate_bruteforce,
    human_time,
    pwned_count,
)
import base64
import hashlib
import io
import os
import urllib.error


class CyberShieldTests(unittest.TestCase):
    def test_complexity_score_bounds(self):
        self.assertEqual(complexity_score(""), 0)
        self.assertEqual(complexity_score("tR7#kq!2vLp9xZ"), 100)
        self.assertLessEqual(complexity_score("Aa1!long-password"), 100)

    def test_dictionary_word_plus_year_is_not_strong(self):
        # Regression: brute force alone rated this "very strong, 26 years".
        report = analyze_password("Verano2024")
        self.assertLessEqual(report.score, 1)
        self.assertIn("tip_year", report.tips)
        gpu = "High-end GPU (~1B/sec)"
        self.assertLess(report.realistic[gpu], 1)
        self.assertGreater(report.bruteforce[gpu], 86400 * 365)

    def test_leaked_and_leet_passwords_are_very_weak(self):
        for password in ("P@ssw0rd", "qwerty123", "hola1234"):
            with self.subTest(password=password):
                self.assertLessEqual(analyze_password(password).score, 1)
        self.assertIn("tip_leet", analyze_password("P@ssw0rd").tips)

    def test_random_password_is_strong_and_only_gets_praise(self):
        report = analyze_password("tR7#kq!2vLp9xZ")
        self.assertEqual(report.score, 4)
        self.assertEqual(report.tips, ("tip_strong",))

    def test_realistic_time_never_exceeds_brute_force(self):
        for password in ("Verano2024", "tR7#kq!2vLp9xZ", "a", "Aa1!" * 40):
            report = analyze_password(password)
            for label, seconds in report.realistic.items():
                self.assertLessEqual(seconds, report.bruteforce[label])

    def test_human_time_is_readable_and_localised(self):
        self.assertEqual(human_time(float("inf"), "es"), "más de un millón de años")
        self.assertEqual(human_time(1e40), "over a million years")
        self.assertEqual(human_time(0.0), "instantly")
        self.assertEqual(human_time(90, "es"), "1.50 minutos")

    def test_caesar_round_trip(self):
        encrypted = cybershield.caesar_encrypt("Attack ABC xyz", 7)
        self.assertEqual(cybershield.caesar_decrypt(encrypted, 7), "Attack ABC xyz")

    def test_xor_round_trip(self):
        encrypted = cybershield.xor_encrypt("Authorized audit", "blue-team")
        self.assertEqual(cybershield.xor_decrypt(encrypted, "blue-team"), "Authorized audit")

    def test_xor_requires_key(self):
        with self.assertRaises(ValueError):
            cybershield.xor_encrypt("data", "")

    def test_large_password_estimate_does_not_overflow(self):
        estimate = estimate_bruteforce("Aa1!" * 300)
        self.assertTrue(all(value >= 0 for value in estimate.values()))
        self.assertEqual(human_time(estimate["Supercomputer (~1T/sec)"]), "over a million years")
        self.assertIn("tip_repeat", analyze_password("Aa1!" * 300).tips)  # a repeated block, not strength

    @unittest.skipUnless(cybershield.CRYPTO_AVAILABLE, "cryptography is not installed")
    def test_aes128_gcm_round_trip(self):
        encrypted = cybershield.aes_encrypt("Blue team message", "strong-key", 16)
        self.assertEqual(
            cybershield.aes_decrypt(encrypted, "strong-key"),
            "Blue team message",
        )

    @unittest.skipUnless(cybershield.CRYPTO_AVAILABLE, "cryptography is not installed")
    def test_aes256_gcm_round_trip_and_wrong_key(self):
        encrypted = cybershield.aes_encrypt("Sensitive educational text", "correct-key", 32)
        self.assertEqual(
            cybershield.aes_decrypt(encrypted, "correct-key"),
            "Sensitive educational text",
        )
        with self.assertRaises(ValueError):
            cybershield.aes_decrypt(encrypted, "wrong-key")

    def test_file_encryption_round_trip_and_wrong_key(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "document.bin"
            encrypted = Path(directory) / "document.bin.cyber"
            restored = Path(directory) / "restored.bin"
            source.write_bytes(b"\x00\x01CyberShield\xff")

            aes_encrypt_file(source, encrypted, "correct-key")
            aes_decrypt_file(encrypted, restored, "correct-key")
            self.assertEqual(source.read_bytes(), restored.read_bytes())

            with self.assertRaises(ValueError):
                aes_decrypt_file(encrypted, Path(directory) / "wrong.bin", "wrong-key")

    def test_file_destination_requires_explicit_overwrite(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "source.bin"
            destination = Path(directory) / "destination.bin"
            source.write_bytes(b"test")
            destination.write_bytes(b"existing")

            with self.assertRaises(FileExistsError):
                aes_encrypt_file(source, destination, "key")

    def test_cli_parser_has_expected_commands(self):
        from cybershield_cli import build_parser

        parser = build_parser()
        text_args = parser.parse_args(["text", "encrypt", "--aes128"])
        file_args = parser.parse_args(["file", "decrypt", "input.cyber", "output.bin"])
        self.assertEqual(text_args.mode, "encrypt")
        self.assertTrue(text_args.aes128)
        self.assertEqual(file_args.mode, "decrypt")

    def test_english_is_default_and_spanish_is_available(self):
        from cybershield_i18n import set_language, translate

        set_language("en")
        self.assertEqual(translate("accept"), "Accept")
        set_language("es")
        self.assertEqual(translate("accept"), "Aceptar")
        self.assertEqual(translate("password_checker"), "Analizador de contraseñas")
        set_language("en")


    def test_header_is_authenticated(self):
        # v2 binds magic, key size, salt and nonce to the GCM tag (AAD).
        envelope = bytearray(base64.b64decode(cybershield.aes_encrypt_text("secret", "pw-123")))
        self.assertTrue(envelope.startswith(b"CS2"))
        envelope[3] ^= 1  # switch AES-256 to AES-128 in the header
        with self.assertRaises(ValueError):
            cybershield.aes_decrypt_text(base64.b64encode(bytes(envelope)).decode(), "pw-123")

    def test_legacy_v1_envelopes_still_decrypt(self):
        from cryptography.hazmat.primitives.ciphers.aead import AESGCM
        import cybershield_core as core
        salt, nonce = os.urandom(16), os.urandom(12)
        key = core.derive_key("pw-123", salt, 32)
        text_v1 = b"CS1" + b"\x01" + salt + nonce + AESGCM(key).encrypt(nonce, b"old text", None)
        self.assertEqual(core.aes_decrypt_text(base64.b64encode(text_v1).decode(), "pw-123"), "old text")
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "old.csf"
            source.write_bytes(b"CSF1" + b"\x01" + salt + nonce + AESGCM(key).encrypt(nonce, b"old file", b"CSF1"))
            target = Path(directory) / "old.txt"
            aes_decrypt_file(source, target, "pw-123")
            self.assertEqual(target.read_bytes(), b"old file")

    def test_pwned_check_sends_only_hash_prefix(self):
        digest = hashlib.sha1(b"Verano2024").hexdigest().upper()
        seen = {}

        class Response(io.BytesIO):
            def __enter__(self):
                return self
            def __exit__(self, *exc):
                return False

        def fake_open(request, timeout):
            seen["url"] = request.full_url
            seen["padding"] = request.get_header("Add-padding")
            return Response(f"0000000000000000000000000000000000A:0\r\n{digest[5:]}:1234\r\n".encode())

        self.assertEqual(pwned_count("Verano2024", opener=fake_open), 1234)
        self.assertTrue(seen["url"].endswith("/range/" + digest[:5]))
        self.assertNotIn("Verano2024", seen["url"])
        self.assertEqual(seen["padding"], "true")
        self.assertEqual(pwned_count("tR7#kq!2vLp9xZ", opener=fake_open), 0)

    def test_pwned_check_reports_network_errors(self):
        def offline(request, timeout):
            raise urllib.error.URLError("offline")
        with self.assertRaises(ConnectionError):
            pwned_count("anything", opener=offline)

if __name__ == "__main__":
    unittest.main()
