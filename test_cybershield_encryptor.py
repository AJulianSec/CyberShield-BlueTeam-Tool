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

from cybershield_core import aes_encrypt_file, aes_decrypt_file


class CyberShieldTests(unittest.TestCase):
    def test_complexity_score_bounds(self):
        self.assertEqual(cybershield.complexity_score_simple(""), 0)
        self.assertGreater(cybershield.complexity_score_simple("Aa1!long-password"), 79)
        self.assertLessEqual(cybershield.complexity_score_simple("Aa1!long-password"), 100)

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
        estimate = cybershield.estimate_bruteforce_time(
            "Aa1!" * 300,
            return_seconds_for="Supercomputer (~1T/sec)",
        )
        self.assertTrue(estimate is None or estimate >= 0)
        text = cybershield.estimate_bruteforce_time("Aa1!" * 300)
        self.assertIn("effectively beyond practical estimates", text)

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


if __name__ == "__main__":
    unittest.main()
