"""Cryptographic and password-analysis core for CyberShield."""

from __future__ import annotations

import base64
import math
import os
from pathlib import Path
from typing import Optional

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC


PBKDF2_ITERATIONS = 600_000
TEXT_MAGIC = b"CS1"
FILE_MAGIC = b"CSF1"
SALT_SIZE = 16
NONCE_SIZE = 12
MAX_FILE_SIZE = 512 * 1024 * 1024

ATTACKER_PROFILES = {
    "Home PC (~1M/sec)": 1e6,
    "High-end GPU (~1B/sec)": 1e9,
    "Supercomputer (~1T/sec)": 1e12,
}


def has_lower(value: str) -> bool:
    return any(character.islower() for character in value)


def has_upper(value: str) -> bool:
    return any(character.isupper() for character in value)


def has_symbol(value: str) -> bool:
    return any(not character.isalnum() for character in value)


def complexity_score(password: str) -> int:
    variety = sum((
        has_lower(password),
        has_upper(password),
        has_symbol(password),
        any(character.isdigit() for character in password),
    ))
    score = min(20, len(password) * 5) + variety * 20
    return max(0, min(100, score))


def password_suggestions(password: str) -> list[str]:
    suggestions = []
    if len(password) < 12:
        suggestions.append("Increase length (minimum 12 characters).")
    if not has_lower(password):
        suggestions.append("Add lowercase letters.")
    if not has_upper(password):
        suggestions.append("Add uppercase letters.")
    if not any(character.isdigit() for character in password):
        suggestions.append("Add numbers.")
    if not has_symbol(password):
        suggestions.append("Add special symbols (!,@,#, etc.).")
    if not suggestions:
        suggestions.append("Strong password — good job. Consider using a password manager.")
    return suggestions


def human_time(seconds: float) -> str:
    if math.isinf(seconds):
        return "effectively beyond practical estimates"
    if math.isnan(seconds) or seconds < 0:
        return "N/A"
    if seconds < 1:
        return f"{seconds * 1000:.2f} ms"
    if seconds < 60:
        return f"{seconds:.2f} seconds"
    minutes = seconds / 60
    if minutes < 60:
        return f"{minutes:.2f} minutes"
    hours = minutes / 60
    if hours < 24:
        return f"{hours:.2f} hours"
    days = hours / 24
    if days < 365:
        return f"{days:.2f} days"
    years = days / 365
    if years < 1000:
        return f"{years:.2f} years"
    return f"{years / 1000:.2f} millennia"


def estimate_bruteforce(password: str) -> dict[str, float]:
    charset_size = (
        (26 if has_lower(password) else 0)
        + (26 if has_upper(password) else 0)
        + (10 if any(character.isdigit() for character in password) else 0)
        + (32 if has_symbol(password) else 0)
    )
    charset_size = charset_size or 1
    log2_combinations = max(1, len(password)) * math.log2(charset_size)

    estimates: dict[str, float] = {}
    for label, rate in ATTACKER_PROFILES.items():
        log2_seconds = log2_combinations - math.log2(rate)
        estimates[label] = float("inf") if log2_seconds > 1023 else math.pow(2.0, log2_seconds)
    return estimates


def derive_key(password: str, salt: bytes, key_size: int) -> bytes:
    if key_size not in (16, 32):
        raise ValueError("AES key size must be 128 or 256 bits.")
    if len(salt) != SALT_SIZE:
        raise ValueError("Invalid salt length.")
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=key_size,
        salt=salt,
        iterations=PBKDF2_ITERATIONS,
    )
    return kdf.derive(password.encode("utf-8"))


def aes_encrypt_text(text: str, password: str, key_size: int = 32) -> str:
    if not password:
        raise ValueError("A password is required.")
    salt = os.urandom(SALT_SIZE)
    nonce = os.urandom(NONCE_SIZE)
    key = derive_key(password, salt, key_size)
    ciphertext = AESGCM(key).encrypt(nonce, text.encode("utf-8"), None)
    envelope = TEXT_MAGIC + bytes((1 if key_size == 32 else 0,)) + salt + nonce + ciphertext
    return base64.b64encode(envelope).decode("ascii")


def aes_decrypt_text(envelope_b64: str, password: str) -> str:
    if not password:
        raise ValueError("A password is required.")
    try:
        envelope = base64.b64decode(envelope_b64, validate=True)
        minimum_size = len(TEXT_MAGIC) + 1 + SALT_SIZE + NONCE_SIZE + 16
        if len(envelope) < minimum_size or not envelope.startswith(TEXT_MAGIC):
            raise ValueError("Invalid encrypted text envelope.")
        key_size = 32 if envelope[len(TEXT_MAGIC)] == 1 else 16
        offset = len(TEXT_MAGIC) + 1
        salt = envelope[offset:offset + SALT_SIZE]
        nonce = envelope[offset + SALT_SIZE:offset + SALT_SIZE + NONCE_SIZE]
        ciphertext = envelope[offset + SALT_SIZE + NONCE_SIZE:]
        key = derive_key(password, salt, key_size)
        plaintext = AESGCM(key).decrypt(nonce, ciphertext, None)
        return plaintext.decode("utf-8")
    except (InvalidTag, UnicodeDecodeError, ValueError) as exc:
        raise ValueError("Decryption failed: wrong password or corrupt data.") from exc
    except Exception as exc:
        raise ValueError("Invalid encrypted text envelope.") from exc


def aes_encrypt_file(
    source: Path,
    destination: Path,
    password: str,
    key_size: int = 32,
    overwrite: bool = False,
) -> None:
    if not password:
        raise ValueError("A password is required.")
    source = Path(source)
    destination = Path(destination)
    if not source.is_file():
        raise FileNotFoundError(f"Input file not found: {source}")
    if source.resolve() == destination.resolve():
        raise ValueError("Source and destination must be different files.")
    if destination.exists() and not overwrite:
        raise FileExistsError(f"Destination already exists: {destination}")
    file_size = source.stat().st_size
    if file_size > MAX_FILE_SIZE:
        raise ValueError("File exceeds the 512 MiB safe limit.")
    data = source.read_bytes()

    salt = os.urandom(SALT_SIZE)
    nonce = os.urandom(NONCE_SIZE)
    key = derive_key(password, salt, key_size)
    ciphertext = AESGCM(key).encrypt(nonce, data, FILE_MAGIC)
    envelope = FILE_MAGIC + bytes((1 if key_size == 32 else 0,)) + salt + nonce + ciphertext
    destination.parent.mkdir(parents=True, exist_ok=True)
    temporary = destination.with_name(destination.name + ".tmp")
    temporary.write_bytes(envelope)
    os.replace(temporary, destination)


def aes_decrypt_file(
    source: Path,
    destination: Path,
    password: str,
    overwrite: bool = False,
) -> None:
    if not password:
        raise ValueError("A password is required.")
    source = Path(source)
    destination = Path(destination)
    if not source.is_file():
        raise FileNotFoundError(f"Encrypted file not found: {source}")
    if source.resolve() == destination.resolve():
        raise ValueError("Source and destination must be different files.")
    if destination.exists() and not overwrite:
        raise FileExistsError(f"Destination already exists: {destination}")
    if source.stat().st_size > MAX_FILE_SIZE + SALT_SIZE + NONCE_SIZE + 16:
        raise ValueError("Encrypted file exceeds the 512 MiB safe limit.")
    envelope = source.read_bytes()
    minimum_size = len(FILE_MAGIC) + 1 + SALT_SIZE + NONCE_SIZE + 16
    if len(envelope) < minimum_size or not envelope.startswith(FILE_MAGIC):
        raise ValueError("Invalid CyberShield file envelope.")
    key_size = 32 if envelope[len(FILE_MAGIC)] == 1 else 16
    offset = len(FILE_MAGIC) + 1
    salt = envelope[offset:offset + SALT_SIZE]
    nonce = envelope[offset + SALT_SIZE:offset + SALT_SIZE + NONCE_SIZE]
    ciphertext = envelope[offset + SALT_SIZE + NONCE_SIZE:]

    try:
        key = derive_key(password, salt, key_size)
        plaintext = AESGCM(key).decrypt(nonce, ciphertext, FILE_MAGIC)
    except InvalidTag as exc:
        raise ValueError("Decryption failed: wrong password or corrupt data.") from exc

    destination.parent.mkdir(parents=True, exist_ok=True)
    temporary = destination.with_name(destination.name + ".tmp")
    temporary.write_bytes(plaintext)
    os.replace(temporary, destination)
