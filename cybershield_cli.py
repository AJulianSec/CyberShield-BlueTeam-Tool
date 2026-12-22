"""Command-line interface for CyberShield."""

from __future__ import annotations

import argparse
import getpass
import sys
from pathlib import Path

from cybershield_core import (
    aes_decrypt_file,
    aes_decrypt_text,
    aes_encrypt_file,
    aes_encrypt_text,
    STRENGTH_KEYS,
    analyze_password,
    human_time,
)
from cybershield_i18n import set_language, translate


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="cybershield",
        description="Authorized educational password analysis and AES-GCM encryption.",
    )
    parser.add_argument("--language", choices=("en", "es"), default="en")
    subparsers = parser.add_subparsers(dest="command", required=True)

    text_parser = subparsers.add_parser("text", help="Encrypt or decrypt text")
    text_parser.add_argument("mode", choices=("encrypt", "decrypt"))
    text_parser.add_argument("--aes128", action="store_true")
    text_parser.add_argument("--value", help="Inline text; otherwise read from standard input")

    file_parser = subparsers.add_parser("file", help="Encrypt or decrypt a file")
    file_parser.add_argument("mode", choices=("encrypt", "decrypt"))
    file_parser.add_argument("source", type=Path)
    file_parser.add_argument("destination", type=Path)
    file_parser.add_argument("--aes128", action="store_true")
    file_parser.add_argument("--force", action="store_true", help="Overwrite the destination")

    subparsers.add_parser("password", help="Analyze a password")
    subparsers.add_parser("gui", help="Launch the graphical interface")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    set_language(args.language)
    if args.command == "gui":
        from cybershield_encryptor import main as gui_main
        gui_main()
        return 0

    if args.command == "password":
        password = getpass.getpass("Contraseña: " if args.language == "es" else "Password: ")
        report = analyze_password(password)
        print(f"{translate('strength')}: {translate(STRENGTH_KEYS[report.score])} ({report.score}/4)")
        for label in report.realistic:
            print(f"{label}")
            print(f"   {translate('realistic_time')}: {human_time(report.realistic[label], args.language)}")
            print(f"   {translate('bruteforce_time')}: {human_time(report.bruteforce[label], args.language)}")
        for tip in report.tips:
            print(f"- {translate(tip)}")
        return 0

    password = getpass.getpass("Contraseña: " if args.language == "es" else "Password: ")
    key_size = 16 if getattr(args, "aes128", False) else 32

    try:
        if args.command == "text":
            value = args.value if args.value is not None else sys.stdin.read()
            if args.mode == "encrypt":
                print(aes_encrypt_text(value, password, key_size))
            else:
                print(aes_decrypt_text(value, password))
        else:
            if args.mode == "encrypt":
                aes_encrypt_file(args.source, args.destination, password, key_size, args.force)
            else:
                aes_decrypt_file(args.source, args.destination, password, args.force)
            print(f"Completed: {args.destination}")
        return 0
    except (OSError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
