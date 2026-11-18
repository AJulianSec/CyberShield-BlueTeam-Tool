"""English-by-default localization for CyberShield."""

from __future__ import annotations

import os


SUPPORTED_LANGUAGES = ("en", "es")
DEFAULT_LANGUAGE = "en"
current_language = os.environ.get("CYBERSHIELD_LANG", DEFAULT_LANGUAGE).lower()
if current_language not in SUPPORTED_LANGUAGES:
    current_language = DEFAULT_LANGUAGE


TRANSLATIONS = {
    "en": {
        "ethical_title": "Ethical Use Agreement",
        "ethical_heading": "Educational and Ethical Use Only",
        "ethical_text": (
            "This software is intended only for educational purposes, "
            "ethical cybersecurity research, and authorized defensive auditing.\n\n"
            "Do NOT use it to harm, exploit, or access systems without permission.\n\n"
            "By accepting, you confirm that your actions will remain ethical and legal."
        ),
        "language": "Language",
        "accept": "Accept",
        "decline": "Decline",
        "app_title": "CyberShield Encryptor — AjulianSec",
        "app_heading": "CyberShield Encryptor — Blue Team Tool",
        "app_warning": "Educational and defensive auditing use only.\nDo not use for illegal activities.",
        "security_tools": "Security Tools",
        "password_checker": "Password Checker",
        "encrypt_text": "Encrypt Text",
        "decrypt_text": "Decrypt Text",
        "file_crypto": "Encrypt / Decrypt File",
        "how_it_works": "How it Works",
        "security_practices": "Security Best Practices",
        "close": "Close",
        "enter_password": "Enter password:",
        "attack_profile": "Attack profile:",
        "show_all_profiles": "Show all profiles",
        "strength": "Strength",
        "suggestions": "Suggestions",
        "estimated_time": "Estimated brute-force time",
        "source_file": "Source file:",
        "browse": "Browse",
        "password": "Password:",
        "operation": "Operation:",
        "encrypt": "Encrypt",
        "decrypt": "Decrypt",
        "execute": "Execute",
        "choose_output": "Choose output file",
        "confirm_overwrite": "Confirm overwrite",
        "overwrite_question": "The file already exists:\n{}\n\nOverwrite it?",
        "select_source": "Select a source file and enter a password.",
        "error": "Error",
        "success": "Success",
        "completed": "Completed:",
        "algorithm": "Algorithm:",
        "text": "Text:",
        "key_parameter": "Key / Parameter:",
        "result": "Result:",
        "please_enter_text": "Please enter text.",
        "key_required_xor": "Key required for XOR.",
        "invalid_caesar": "Caesar key must be an integer shift.",
        "key_required_aes": "Key required for AES.",
    },
    "es": {
        "ethical_title": "Acuerdo de uso ético",
        "ethical_heading": "Solo con fines educativos y éticos",
        "ethical_text": (
            "Este software está destinado únicamente a fines educativos, "
            "investigación ética de ciberseguridad y auditoría defensiva autorizada.\n\n"
            "NO lo uses para causar daño, explotar sistemas o acceder sin permiso.\n\n"
            "Al aceptar, confirmas que tus acciones serán éticas y legales."
        ),
        "language": "Idioma",
        "accept": "Aceptar",
        "decline": "Rechazar",
        "app_title": "CyberShield Encryptor — AjulianSec",
        "app_heading": "CyberShield Encryptor — Herramienta Blue Team",
        "app_warning": "Solo para uso educativo y auditoría defensiva.\nNo lo uses para actividades ilegales.",
        "security_tools": "Herramientas de seguridad",
        "password_checker": "Analizador de contraseñas",
        "encrypt_text": "Cifrar texto",
        "decrypt_text": "Descifrar texto",
        "file_crypto": "Cifrar / descifrar archivo",
        "how_it_works": "Cómo funciona",
        "security_practices": "Buenas prácticas de seguridad",
        "close": "Cerrar",
        "enter_password": "Introduce la contraseña:",
        "attack_profile": "Perfil de ataque:",
        "show_all_profiles": "Mostrar todos los perfiles",
        "strength": "Fortaleza",
        "suggestions": "Sugerencias",
        "estimated_time": "Tiempo estimado de fuerza bruta",
        "source_file": "Archivo origen:",
        "browse": "Examinar",
        "password": "Contraseña:",
        "operation": "Operación:",
        "encrypt": "Cifrar",
        "decrypt": "Descifrar",
        "execute": "Ejecutar",
        "choose_output": "Elegir archivo de salida",
        "confirm_overwrite": "Confirmar sobrescritura",
        "overwrite_question": "El archivo ya existe:\n{}\n\n¿Sobrescribirlo?",
        "select_source": "Selecciona un archivo origen e introduce una contraseña.",
        "error": "Error",
        "success": "Éxito",
        "completed": "Completado:",
        "algorithm": "Algoritmo:",
        "text": "Texto:",
        "key_parameter": "Clave / parámetro:",
        "result": "Resultado:",
        "please_enter_text": "Introduce texto.",
        "key_required_xor": "Se requiere una clave para XOR.",
        "invalid_caesar": "La clave César debe ser un desplazamiento entero.",
        "key_required_aes": "Se requiere una clave para AES.",
    },
}


def set_language(language: str) -> str:
    global current_language
    current_language = language.lower() if language.lower() in SUPPORTED_LANGUAGES else DEFAULT_LANGUAGE
    return current_language


def get_language() -> str:
    return current_language


def translate(key: str, *args: object) -> str:
    value = TRANSLATIONS[current_language].get(key, TRANSLATIONS[DEFAULT_LANGUAGE].get(key, key))
    return value.format(*args) if args else value
