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
        "estimated_time": "Estimated time to crack it",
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
        "strength_0": "Very weak",
        "strength_1": "Weak",
        "strength_2": "Fair",
        "strength_3": "Good",
        "strength_4": "Strong",
        "realistic_time": "realistic attack (wordlists and patterns)",
        "bruteforce_time": "pure brute force",
        "tip_length": "Use at least 12 characters; a long passphrase is easier to remember.",
        "tip_dictionary": "It contains a dictionary word or a common name: attackers try those first.",
        "tip_common": "It is (or looks like) one of the most leaked passwords.",
        "tip_leet": "Swapping letters for symbols (P@ssw0rd) does not fool cracking tools.",
        "tip_year": "Avoid years and dates: they are the first suffix attackers add.",
        "tip_sequence": "Avoid sequences such as 1234 or abcd.",
        "tip_repeat": "Avoid repeated characters or blocks (aaaa, abcabc).",
        "tip_keyboard": "Avoid keyboard patterns such as qwerty or asdf.",
        "tip_passphrase": "Try four or more random unrelated words, or a password manager.",
        "tip_strong": "Strong password. Use it only for this account and keep it in a password manager.",
        "check_leaks": "Check online whether it has been leaked",
        "leaks_privacy": "Only the first 5 characters of its SHA-1 hash are sent (Have I Been Pwned, k-anonymity). The password never leaves this computer.",
        "leaks_checking": "Checking known breaches...",
        "leaks_found": "Leaked {count} times in known breaches: do not use it.",
        "leaks_none": "Not found in known breaches. That does not make it strong.",
        "leaks_error": "Could not reach the breach database. Check your connection.",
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
        "estimated_time": "Tiempo estimado para romperla",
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
        "strength_0": "Muy débil",
        "strength_1": "Débil",
        "strength_2": "Regular",
        "strength_3": "Buena",
        "strength_4": "Fuerte",
        "realistic_time": "ataque realista (diccionarios y patrones)",
        "bruteforce_time": "fuerza bruta pura",
        "tip_length": "Usa al menos 12 caracteres; una frase larga es más fácil de recordar.",
        "tip_dictionary": "Contiene una palabra de diccionario o un nombre común: es lo primero que se prueba.",
        "tip_common": "Es (o se parece a) una de las contraseñas más filtradas.",
        "tip_leet": "Cambiar letras por símbolos (P@ssw0rd) no engaña a las herramientas de cracking.",
        "tip_year": "Evita años y fechas: es el primer sufijo que añade un atacante.",
        "tip_sequence": "Evita secuencias como 1234 o abcd.",
        "tip_repeat": "Evita caracteres o bloques repetidos (aaaa, abcabc).",
        "tip_keyboard": "Evita patrones de teclado como qwerty o asdf.",
        "tip_passphrase": "Prueba con cuatro o más palabras al azar sin relación, o usa un gestor de contraseñas.",
        "tip_strong": "Contraseña fuerte. Úsala solo para esta cuenta y guárdala en un gestor de contraseñas.",
        "check_leaks": "Comprobar en línea si se ha filtrado",
        "leaks_privacy": "Solo se envían los 5 primeros caracteres de su hash SHA-1 (Have I Been Pwned, k-anonymity). La contraseña no sale de este equipo.",
        "leaks_checking": "Buscando en filtraciones conocidas...",
        "leaks_found": "Aparece {count} veces en filtraciones conocidas: no la uses.",
        "leaks_none": "No aparece en filtraciones conocidas. Eso no la hace fuerte.",
        "leaks_error": "No se pudo conectar con la base de filtraciones. Revisa la conexión.",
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
