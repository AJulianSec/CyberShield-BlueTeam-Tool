![CyberShield Encryptor](cybershieldencryptor_BANNER.jpg)


# CyberShield Encryptor

**Educational, ethical and authorized use only.**  
CyberShield Encryptor is designed for learning, ethical cybersecurity research, and authorized defensive auditing. **Do NOT use this software for illegal or harmful activities.**

---

## Overview

CyberShield Encryptor is a Python tool with a **graphical interface and a command-line interface** that share the same core. It is built for cybersecurity students and defensive practice. It lets you:

- Rate **password strength the way an attacker cracks it**: wordlists, leaked passwords, years, keyboard patterns and leetspeak first, not only length.
- Show **two estimates side by side**, realistic attack vs. pure brute force, so you can see why `Verano2024` looks safe and is not.
- Generate **specific suggestions** (in English and Spanish) for what makes a password weak.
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

### 1. Clone the Repository
```bash
git clone https://github.com/AJulianSec/CyberShield-BlueTeam-Tool.git
cd CyberShield-BlueTeam-Tool
```

### 2. Create an Environment and Install Dependencies
```bash
python -m venv .venv
.venv\Scripts\activate
python -m pip install -U pip
python -m pip install -r requirements.txt
```

### 3. Run the Application
```bash
python cybershield_encryptor.py
```

## Testing

```bash
python -m unittest discover -p "test_*.py"
```

The tests include regressions for the old brute-force-only rating (for example, `Verano2024` must not be rated strong).

## Verifying the Source

Each commit is identified by its Git hash, and GitHub Actions runs the test suite on every push. A table of file hashes inside this README would not prove integrity: anyone able to change the code could change the table too, and it goes stale with every commit. To verify a download, compare it against a tagged release on GitHub, or check the commit hash with `git log`.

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
- Caesar and XOR are educational transformations, not secure encryption.
- Cracking times are estimates. Real attacks also depend on how the password is stored: a site using bcrypt or Argon2 slows an attacker by orders of magnitude compared with a fast unsalted hash.
