"""Cryptographic and password-analysis core for CyberShield."""

from __future__ import annotations

import base64
import hashlib
import math
import os
import urllib.error
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

from zxcvbn import zxcvbn

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC


PBKDF2_ITERATIONS = 600_000
# v1 authenticated only part of the header; v2 authenticates the whole header
# (magic, key size, salt, nonce) as GCM associated data. v1 is still readable.
TEXT_MAGIC_V1 = b"CS1"
FILE_MAGIC_V1 = b"CSF1"
TEXT_MAGIC = b"CS2"
FILE_MAGIC = b"CSF2"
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


# Words an attacker tries first in Spanish/Catalan wordlists. zxcvbn ships English
# dictionaries only, so "Verano2024" would otherwise look strong.
COMMON_WORDS = (
    "hola", "adios", "amor", "teamo", "tequiero", "contrasena", "contraseña", "clave", "secreto",
    "verano", "invierno", "primavera", "otono", "otoño", "enero", "febrero", "marzo", "abril", "mayo",
    "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre", "lunes", "martes",
    "miercoles", "jueves", "viernes", "sabado", "domingo", "barcelona", "madrid", "valencia", "sevilla",
    "bilbao", "zaragoza", "malaga", "espana", "españa", "catalunya", "cataluna", "futbol", "barca",
    "realmadrid", "atleti", "betis", "perro", "gato", "casa", "familia", "mama", "papa", "hermano",
    "princesa", "dragon", "sol", "luna", "estrella", "cielo", "playa", "fiesta", "feliz", "bonita",
    "guapo", "guapa", "chocolate", "cerveza", "dinero", "trabajo", "empresa", "admin", "usuario",
    "bienvenido", "estiu", "hivern", "tardor", "gener", "febrer", "abril", "maig", "juny", "juliol",
    "setembre", "octubre", "novembre", "desembre", "contrasenya", "clau", "gos", "gat", "adeu",
)

STRENGTH_KEYS = ("strength_0", "strength_1", "strength_2", "strength_3", "strength_4")
_MAX_ANALYSED_LENGTH = 72  # zxcvbn refuses longer input (bcrypt has the same limit); the rest is ignored


@dataclass(frozen=True)
class PasswordReport:
    """What an attacker would face. ``score`` is 0 (trivial) to 4 (strong)."""

    score: int
    guesses: float
    bruteforce: dict[str, float]  # seconds per attacker profile, trying every combination
    realistic: dict[str, float]   # seconds per profile with wordlists and patterns first
    tips: tuple[str, ...]         # i18n keys, most useful first


def analyze_password(password: str, user_inputs: tuple[str, ...] = ()) -> PasswordReport:
    """Rate a password the way a real attacker would crack it, not only by length.

    Brute force alone says "Verano2024" needs years; a dictionary + year rule
    finds it in seconds. Both numbers are returned so the difference is visible.
    """
    bruteforce = estimate_bruteforce(password)
    if not password:
        return PasswordReport(0, 0.0, bruteforce, dict.fromkeys(ATTACKER_PROFILES, 0.0), ("tip_length",))

    result = zxcvbn(password[:_MAX_ANALYSED_LENGTH], user_inputs=[*COMMON_WORDS, *user_inputs])
    guesses = float(result["guesses"])
    realistic = {
        label: min(guesses / rate, bruteforce[label]) for label, rate in ATTACKER_PROFILES.items()
    }

    tips: list[str] = []
    def add(key: str) -> None:
        if key not in tips:
            tips.append(key)

    for match in result["sequence"]:
        pattern = match.get("pattern")
        if pattern == "dictionary":
            if match.get("l33t"):
                add("tip_leet")
            add("tip_common" if match.get("dictionary_name") == "passwords" else "tip_dictionary")
        elif pattern in ("date",) or (pattern == "regex" and match.get("regex_name") == "recent_year"):
            add("tip_year")
        elif pattern == "sequence":
            add("tip_sequence")
        elif pattern == "repeat":
            add("tip_repeat")
        elif pattern == "spatial":
            add("tip_keyboard")
    if len(password) < 12:
        add("tip_length")
    score = int(result["score"])
    if score >= 4:
        tips = ["tip_strong"]  # nothing left to fix: do not nag about harmless words in a passphrase
    elif score < 3:
        add("tip_passphrase")
    if not tips:
        add("tip_strong")
    return PasswordReport(score, guesses, bruteforce, realistic, tuple(tips))


def complexity_score(password: str) -> int:
    """0-100 value for a progress bar, derived from the realistic rating."""
    return 0 if not password else (analyze_password(password).score + 1) * 20


_UNITS = {
    "en": ("instantly", "ms", "seconds", "minutes", "hours", "days", "years", "over a million years", "N/A"),
    "es": ("al instante", "ms", "segundos", "minutos", "horas", "días", "años", "más de un millón de años", "N/D"),
}


def human_time(seconds: float, language: str = "en") -> str:
    """Readable duration; anything past a million years is just "over a million years"."""
    instantly, ms, sec, mins, hours, days, years, huge, na = _UNITS.get(language, _UNITS["en"])
    if math.isnan(seconds) or seconds < 0:
        return na
    if math.isinf(seconds) or seconds >= 3600 * 24 * 365 * 1e6:
        return huge
    if seconds < 0.001:
        return instantly
    for limit, divisor, unit in ((1, 0.001, ms), (60, 1, sec), (3600, 60, mins), (86400, 3600, hours),
                                 (86400 * 365, 86400, days)):
        if seconds < limit:
            return f"{seconds / divisor:.2f} {unit}" if unit != ms else f"{seconds / divisor:.0f} {ms}"
    return f"{seconds / (86400 * 365):,.0f} {years}".replace(",", "." if language == "es" else ",")


def estimate_bruteforce(password: str) -> dict[str, float]:
    """Seconds to try every combination of the character classes used (theoretical upper bound)."""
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


def _seal(magic: bytes, data: bytes, password: str, key_size: int) -> bytes:
    """Encrypt with AES-GCM; every header byte is bound to the tag through the AAD."""
    if not password:
        raise ValueError("A password is required.")
    salt = os.urandom(SALT_SIZE)
    nonce = os.urandom(NONCE_SIZE)
    header = magic + bytes((1 if key_size == 32 else 0,)) + salt + nonce
    return header + AESGCM(derive_key(password, salt, key_size)).encrypt(nonce, data, header)


def _open(envelope: bytes, password: str, magic_v2: bytes, magic_v1: bytes, legacy_aad: Optional[bytes]) -> bytes:
    """Decrypt a v2 envelope, or a v1 one for files made by older versions."""
    if not password:
        raise ValueError("A password is required.")
    for magic, version in ((magic_v2, 2), (magic_v1, 1)):
        if envelope.startswith(magic):
            break
    else:
        raise ValueError("Invalid CyberShield envelope.")
    header_size = len(magic) + 1 + SALT_SIZE + NONCE_SIZE
    if len(envelope) < header_size + 16:
        raise ValueError("Invalid CyberShield envelope.")
    flag = envelope[len(magic)]
    if version == 2 and flag not in (0, 1):
        raise ValueError("Invalid CyberShield envelope.")
    key_size = 32 if flag == 1 else 16
    salt = envelope[len(magic) + 1:len(magic) + 1 + SALT_SIZE]
    nonce = envelope[header_size - NONCE_SIZE:header_size]
    aad = envelope[:header_size] if version == 2 else legacy_aad
    try:
        return AESGCM(derive_key(password, salt, key_size)).decrypt(nonce, envelope[header_size:], aad)
    except InvalidTag as exc:
        raise ValueError("Decryption failed: wrong password or corrupt data.") from exc


def aes_encrypt_text(text: str, password: str, key_size: int = 32) -> str:
    return base64.b64encode(_seal(TEXT_MAGIC, text.encode("utf-8"), password, key_size)).decode("ascii")


def aes_decrypt_text(envelope_b64: str, password: str) -> str:
    if not password:
        raise ValueError("A password is required.")
    try:
        envelope = base64.b64decode(envelope_b64, validate=True)
    except Exception as exc:
        raise ValueError("Invalid encrypted text envelope.") from exc
    try:
        plaintext = _open(envelope, password, TEXT_MAGIC, TEXT_MAGIC_V1, None)
        return plaintext.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ValueError("Decryption failed: wrong password or corrupt data.") from exc
    except ValueError as exc:
        if "Invalid CyberShield" in str(exc):
            raise ValueError("Invalid encrypted text envelope.") from exc
        raise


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

    envelope = _seal(FILE_MAGIC, data, password, key_size)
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
    try:
        plaintext = _open(envelope, password, FILE_MAGIC, FILE_MAGIC_V1, FILE_MAGIC_V1)
    except ValueError as exc:
        if "Invalid CyberShield" in str(exc):
            raise ValueError("Invalid CyberShield file envelope.") from exc
        raise

    destination.parent.mkdir(parents=True, exist_ok=True)
    temporary = destination.with_name(destination.name + ".tmp")
    temporary.write_bytes(plaintext)
    os.replace(temporary, destination)


# ---------- Leaked-password check (Have I Been Pwned, k-anonymity) ----------

PWNED_RANGE_URL = "https://api.pwnedpasswords.com/range/"


def pwned_count(password: str, timeout: float = 5.0, opener=urllib.request.urlopen) -> int:
    """How many times this password appears in known breaches (0 = not found).

    Only the first 5 hex characters of its SHA-1 hash leave the machine
    (k-anonymity): the service returns every hash suffix sharing that prefix,
    and the match is done locally. "Add-Padding" hides the real answer size.
    Raises ConnectionError when the service cannot be reached.
    """
    if not password:
        return 0
    digest = hashlib.sha1(password.encode("utf-8")).hexdigest().upper()
    prefix, suffix = digest[:5], digest[5:]
    request = urllib.request.Request(
        PWNED_RANGE_URL + prefix,
        headers={"Add-Padding": "true", "User-Agent": "CyberShield-password-checker"},
    )
    try:
        with opener(request, timeout=timeout) as response:
            body = response.read().decode("utf-8", errors="replace")
    except (urllib.error.URLError, OSError, TimeoutError) as exc:
        raise ConnectionError("Could not reach the breach database.") from exc
    for line in body.splitlines():
        candidate, _, count = line.strip().partition(":")
        if candidate == suffix:
            return int(count) if count.isdigit() else 0
    return 0
