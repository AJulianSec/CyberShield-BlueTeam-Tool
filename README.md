![CyberShield Encryptor](cybershieldencryptor_BANNER.jpg)


# CyberShield Encryptor

🌐 **English** · [Español](README.es.md)

[![Tests](https://github.com/AJulianSec/CyberShield-BlueTeam-Tool/actions/workflows/tests.yml/badge.svg)](https://github.com/AJulianSec/CyberShield-BlueTeam-Tool/actions/workflows/tests.yml) [![CodeQL](https://github.com/AJulianSec/CyberShield-BlueTeam-Tool/actions/workflows/codeql.yml/badge.svg)](https://github.com/AJulianSec/CyberShield-BlueTeam-Tool/actions/workflows/codeql.yml) ![Python](https://img.shields.io/badge/Python-3.11+-3776AB?logo=python&logoColor=white) ![License PolyForm Strict](https://img.shields.io/badge/license-PolyForm%20Strict-blue)

**Educational, ethical and authorized use only.**  
CyberShield Encryptor is designed for learning, ethical cybersecurity research, and authorized defensive auditing. **Do NOT use this software for illegal or harmful activities.**

---

## Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Installation](#installation)
- [Testing](#testing)
- [Verifying the Source](#verifying-the-source)
- [Language Selection](#language-selection)
- [Command-Line Interface](#command-line-interface)
- [Project Structure](#project-structure)
- [Cryptography Notes](#cryptography-notes)
- [Limitations](#limitations)
- [Security Policy](#security-policy)
- [Responsible Use](#responsible-use)
- [License](#license)

---

## Overview

CyberShield Encryptor is a Python tool with a **graphical interface and a command-line interface** that share the same core. It is built for cybersecurity students and defensive practice. It lets you:

- Rate **password strength the way an attacker cracks it**: wordlists, leaked passwords, years, keyboard patterns and leetspeak first, not only length.
- Show **two estimates side by side**, realistic attack vs. pure brute force, so you can see why `Verano2024` looks safe and is not.
- Generate **specific suggestions** (in English and Spanish) for what makes a password weak.
- Check whether a password has **appeared in known breaches** (Have I Been Pwned) without sending it: only 5 characters of its SHA-1 hash leave the computer.
- Estimate cracking times for different attacker profiles:
  - Home PC (~1M/sec)
  - High-end GPU (~1B/sec)
  - Supercomputer (~1T/sec)
- Encrypt and decrypt text using:
  - **Caesar Cipher**
  - **XOR Cipher**
  - **AES-128 / AES-256 in GCM mode**, with PBKDF2-HMAC-SHA256 key derivation

The GUI is built with **ttkbootstrap** for a modern, resizable interface with visual feedback (progress bars and color codes).

---

## Features

- **Password Strength Analyzer**
  - Uses [zxcvbn](https://github.com/dwolfhub/zxcvbn-python) (the estimator created at Dropbox) plus a list of common Spanish and Catalan words, which zxcvbn's English dictionaries do not include.
  - Detects dictionary words, leaked passwords, years and dates, sequences, repeats, keyboard patterns and leetspeak (`P@ssw0rd`).
  - Rates from 0 (very weak) to 4 (strong) with a colour-coded meter and one tip per weakness found.
  - Shows the realistic cracking time next to the pure brute-force time for each attacker profile.

  | Password | Realistic attack (GPU) | Pure brute force (GPU) | Rating |
  |---|---|---|---|
  | `Verano2024` | instantly | 27 years | Weak |
  | `P@ssw0rd` | instantly | 70 days | Very weak |
  | `tR7#kq!2vLp9xZ` | 1.2 days | over a million years | Strong |

  ![Password analyser rating Verano2024 as weak and finding it 3,160 times in known breaches](docs/password-analyzer.png)

- **Leaked-password check (optional, online)**
  - Uses the Have I Been Pwned *range* API with k-anonymity: the SHA-1 hash is computed locally, only its first 5 hex characters are sent, and the service answers with every suffix sharing that prefix. The match happens on your computer.
  - `Add-Padding` is requested so the response size does not reveal anything either.
  - It only runs when you press the button (or pass `--check-leaks`); nothing is sent while you type.

- **Text Encryption & Decryption**
  - AES-128 and AES-256 (GCM). Caesar and XOR are included as teaching examples only.
  - Simple interface to encrypt or decrypt text with a key or parameter.
  - Educational tool for understanding encryption basics.
  - Encrypt or decrypt complete files with AES-GCM.

- **GUI and CLI**
  - ttkbootstrap interface in English and Spanish.
  - `cybershield-cli` for scripted use: `password`, `text` and `file` commands.
  - Existing files are never overwritten unless `--force` is passed.

- **Tests**
  - Unit tests run on Windows with GitHub Actions on every push.

---

## Installation

### Download (Windows)

Each [release](https://github.com/AJulianSec/CyberShield-BlueTeam-Tool/releases) includes `CyberShield.exe` (window), `cybershield-cli.exe` (command line) and `SHA256SUMS.txt`. GitHub Actions builds them from the tagged source, so you can check a download before running it:

```powershell
Get-FileHash .\CyberShield.exe -Algorithm SHA256   # must match the line in SHA256SUMS.txt
```

### From source

Requires Python 3.11 or newer.

#### 1. Clone the Repository
```bash
git clone https://github.com/AJulianSec/CyberShield-BlueTeam-Tool.git
cd CyberShield-BlueTeam-Tool
```

#### 2. Create an Environment and Install Dependencies
```bash
python -m venv .venv
.venv\Scripts\activate          # Windows
# source .venv/bin/activate     # Linux / macOS
python -m pip install -U pip
python -m pip install -r requirements.txt
```

#### 3. Run the Application
```bash
python cybershield_encryptor.py            # window
python cybershield_cli.py password         # command line
```

The `cybershield-cli` command used below exists after `python -m pip install .`, or with the `cybershield-cli.exe` of a release. Without installing, write `python cybershield_cli.py` in its place.

## Testing

```bash
python -m unittest discover -p "test_*.py"
```

The tests include regressions for the old brute-force-only rating (for example, `Verano2024` must not be rated strong).

## Verifying the Source

Each commit is identified by its Git hash, and GitHub Actions runs the test suite on every push. A table of file hashes inside this README would not prove integrity: anyone able to change the code could change the table too, and it goes stale with every commit. To verify a download, compare it against a tagged release on GitHub, or check the commit hash with `git log`.

## Language Selection

English is the default application and CLI language. Spanish is available in the graphical interface through the **Language** selector and in the CLI with `--language es`.

```bash
cybershield-cli --language es password
python cybershield_encryptor.py
```

## Command-Line Interface

```bash
cybershield-cli password
cybershield-cli password --check-leaks
cybershield-cli text encrypt --value "Authorized audit text"
cybershield-cli text decrypt
cybershield-cli file encrypt report.pdf report.pdf.cyber
cybershield-cli file decrypt report.pdf.cyber report.pdf
```

The password is asked without echo. In scripts it can be piped instead, as the first line of standard input:

```powershell
"Verano2024" | cybershield-cli --language es password --check-leaks   # exit code 1: leaked
```

`password --check-leaks` exits with 0 (not found), 1 (found in breaches) or 2 (service unreachable), so it can be used in scripts. File operations use a 512 MiB safe limit and never overwrite an existing destination unless `--force` is supplied.

## Project Structure

```text
cybershield_core.py       Shared cryptographic and password-analysis implementation
cybershield_cli.py        Non-interactive command-line interface
cybershield_encryptor.py  Tkinter/ttkbootstrap graphical interface (uses the core, no duplicated logic)
cybershield_i18n.py       English and Spanish texts
test_cybershield_encryptor.py
pyproject.toml
requirements.txt
```

## Cryptography Notes

- AES-128 and AES-256 use AES-GCM, PBKDF2-HMAC-SHA256 with 600,000 iterations, random salt and random nonce.
- GCM authentication rejects wrong keys and modified ciphertext.
- Format v2 (`CS2` for text, `CSF2` for files) also authenticates the whole header (format, key size, salt and nonce) as GCM associated data, so changing any header byte is detected. Files and text made by older versions (v1) can still be decrypted.
- Caesar and XOR are educational transformations, not secure encryption.
- Cracking times are estimates. Real attacks also depend on how the password is stored: a site using bcrypt or Argon2 slows an attacker by orders of magnitude compared with a fast unsalted hash.

## Limitations

- It is a learning tool, not a password manager or a replacement for audited encryption software.
- There is no key recovery: if you forget the password of an encrypted file, the content is lost.
- The strength estimate knows English, plus common Spanish and Catalan words. A weak password in another language can be rated too high.
- The leaked-password check needs Internet access. "Not found" means it is not in that database, not that the password is safe.

## Security Policy

To report a vulnerability privately, see [SECURITY.md](SECURITY.md).

## Responsible Use

Use it to learn and to protect your own data, or data you have permission to handle. Do not use it to lock other people's files, hide illegal activity or attack accounts.

Using this project for illegal or harmful activities is not acceptable. Permission to use the code is not permission to access other people's systems. You are responsible for how you use it.

## License

[PolyForm Strict 1.0.0](LICENSE) ([official page](https://polyformproject.org/licenses/strict/1.0.0)). Free for noncommercial use. You may not sell it, redistribute it, modify it or build new works based on it. The source is public to read and learn from, but this is not an open source license.

Versions published before 28 December 2026 were released under the MIT License and keep it. Third-party dependencies keep their own licenses.

## Author

Developed by **Adrià Julián** as an educational cybersecurity project.
