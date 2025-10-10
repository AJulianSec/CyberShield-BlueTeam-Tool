![CyberShield Encryptor](cybershieldencryptor_BANNER.jpg)


# CyberShield Encryptor 
⚠️ **Educational, Ethical, and Professional Use Only**  
CyberShield Encryptor is designed for learning, ethical cybersecurity research, and authorized defensive auditing. **Do NOT use this software for illegal or harmful activities.**

---

## Overview

CyberShield Encryptor is a **Python GUI application** for blue teams, cybersecurity students, and ethical hackers. It helps users:

- Evaluate **password strength** with interactive feedback.
- Generate **security suggestions** for stronger passwords.
- Estimate **brute-force cracking times** for different attacker profiles:
  - Home PC (~1M/sec)
  - High-end GPU (~1B/sec)
  - Supercomputer (~1T/sec)
- Encrypt and decrypt text using:
  - **Caesar Cipher**
  - **XOR Cipher**
  - **AES-128 / AES-256** (if `cryptography` library is installed)

The GUI is built with **ttkbootstrap** for a modern, resizable interface with visual feedback (progress bars and color codes).

---

## Features

- **Password Strength Analyzer**
  - Checks for length, lowercase, uppercase, numbers, and symbols.
  - Provides recommendations for improvement.
  - Displays a strength meter with visual color coding.
  - Estimates brute-force attack time for multiple attacker profiles.

- **Text Encryption & Decryption**
  - Supports Caesar, XOR, AES-128, and AES-256 (if available).
  - Simple interface to encrypt or decrypt text with a key or parameter.
  - Educational tool for understanding encryption basics.

- **User-Friendly GUI**
  - Modern, resizable design with ttkbootstrap (`superhero` theme).
  - Clear labeling and guided workflows.
  - Progress bars and visual cues for feedback.

- **Security Best Practices**
  - Encourages strong password policies.
  - Designed for learning and defensive use.

---

##  Installation & Execution

### 1️ Clone the Repository
```bash
git clone https://github.com/your-username/CyberShield-Encryptor.git
cd CyberShield-Encryptor
```
### 2 Run the Application
```bash
python .\cybershield_encryptor.py
```





