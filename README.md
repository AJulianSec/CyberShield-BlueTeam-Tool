![CyberShield Encryptor](cybershieldencryptor_BANNER.jpg)


# CyberShield Encryptor

**Educational, ethical and authorized use only.**  
CyberShield Encryptor is designed for learning, ethical cybersecurity research, and authorized defensive auditing. **Do NOT use this software for illegal or harmful activities.**

---

## Overview

CyberShield Encryptor is a Python tool with a **graphical interface and a command-line interface** that share the same core. It is built for cybersecurity students and defensive practice. It lets you:

- Evaluate **password strength** with interactive feedback.
- Generate **security suggestions** for stronger passwords.
- Estimate **brute-force cracking times** for different attacker profiles:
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
  - Checks for length, lowercase, uppercase, numbers, and symbols.
  - Provides recommendations for improvement.
  - Displays a strength meter with visual color coding.
  - Estimates brute-force attack time for multiple attacker profiles.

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
python -m unittest test_cybershield_encryptor.py
```

## Source Integrity (SHA-256)

The following SHA-256 hashes allow users to verify that the Python source files have not been modified after publication.

| File | SHA-256 |
|---|---|
| `cybershield_cli.py` | `FF1A13004FA0F723ACEF5C9FD463F5B8D2E3B71DD95DEE62E662AA11C544203B` |
| `cybershield_core.py` | `874246F06EAF50034C2594B9CF1DAFA50C39F1E3969818F0CCBCF75BEBDE906A` |
| `cybershield_encryptor.py` | `B423FBFCE7CC3654932109E8075EE900457DFB2B334525F1095B45133B7B9D39` |
| `cybershield_i18n.py` | `7CEC24E4FEC03E0F4AC02ED4F87ACF8E2EC68E14967E6E572B333AB7167C7E92` |
| `test_cybershield_encryptor.py` | `8F9401C075F15366303315BA8F251694B5BE4E986B669DF5929DF2E2AE463FB6` |

Verify a file on Windows PowerShell:

```powershell
Get-FileHash .\cybershield_core.py -Algorithm SHA256
```

Verify all Python files:

```powershell
Get-ChildItem -Filter *.py | Get-FileHash -Algorithm SHA256
```

## Language Selection

English is the default application and CLI language. Spanish is available in the graphical interface through the **Language** selector and in the CLI with `--language es`.

```bash
cybershield-cli --language es password
python cybershield_encryptor.py
```

## Command-Line Interface

```bash
cybershield-cli password
cybershield-cli text encrypt --value "Authorized audit text"
cybershield-cli text decrypt
cybershield-cli file encrypt report.pdf report.pdf.cyber
cybershield-cli file decrypt report.pdf.cyber report.pdf
```

File operations use a 512 MiB safe limit and never overwrite an existing destination unless `--force` is supplied.

## Project Structure

```text
cybershield_core.py       Shared cryptographic and password-analysis implementation
cybershield_cli.py        Non-interactive command-line interface
cybershield_encryptor.py  Tkinter/ttkbootstrap graphical interface
test_cybershield_encryptor.py
pyproject.toml
requirements.txt
```

## Cryptography Notes

- AES-128 and AES-256 use AES-GCM, PBKDF2-HMAC-SHA256 with 600,000 iterations, random salt and random nonce.
- GCM authentication rejects wrong keys and modified ciphertext.
- Caesar and XOR are educational transformations, not secure encryption.
- Brute-force estimates are approximations and do not model real attack constraints.
