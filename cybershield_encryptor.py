"""
CyberShield Encryptor — AjulianSec
Enhanced Visual Version (2025)
Blue Team Tool — Educational and ethical use only.

Improvements:
- Realistic brute-force estimator with 3 attacker profiles (PC/GPU/Cluster).
- Larger windows and resizable layouts.
- Feedback visual (progress bar + color) based on estimated cracking time.
- Uses ttkbootstrap with theme 'superhero'.
"""

import sys
import tkinter as tk
import ttkbootstrap as tb
from ttkbootstrap.constants import *
from ttkbootstrap.dialogs import Messagebox
from tkinter import scrolledtext, StringVar, BooleanVar, filedialog
import base64
import math
import os
from pathlib import Path

from cybershield_i18n import (
    SUPPORTED_LANGUAGES,
    get_language,
    set_language,
    translate,
)

from cybershield_core import (
    aes_decrypt_file,
    aes_decrypt_text,
    aes_encrypt_file,
    aes_encrypt_text,
    complexity_score,
    estimate_bruteforce,
    has_lower,
    has_upper,
    has_symbol,
    password_suggestions,
)

# ---------- Initial Ethical Warning ----------
def ethical_warning():
    window = tk.Tk()
    window.title(translate("ethical_title"))
    window.geometry("580x340")
    window.resizable(False, False)
    window.configure(bg="white")

    title = tk.Label(
        window,
        text="⚠️ " + translate("ethical_heading"),
        font=("Segoe UI", 17, "bold"),
        fg="#333333",
        bg="white"
    )
    title.pack(pady=(18, 8))

    text = tk.Label(
        window,
        text=translate("ethical_text"),
        wraplength=520,
        justify="center",
        fg="#222222",
        bg="white",
        font=("Segoe UI", 10)
    )
    text.pack(padx=20, pady=6)

    language_var = tk.StringVar(value="English")
    language_frame = tk.Frame(window, bg="white")
    language_frame.pack(pady=(4, 0))
    language_label = tk.Label(language_frame, text=translate("language") + ":", bg="white")
    language_label.pack(side="left")
    language_combo = tk.OptionMenu(language_frame, language_var, "English", "Español")
    language_combo.pack(side="left", padx=6)

    frame = tk.Frame(window, bg="white")
    frame.pack(pady=10)

    accepted = {"ok": False}

    def accept():
        accepted["ok"] = True
        window.destroy()

    def reject():
        window.destroy()
        sys.exit(0)

    btn1 = tk.Button(
        frame, text="Accept", bg="#4CAF50", fg="white",
        width=14, font=("Segoe UI", 10, "bold"), command=accept
    )
    btn1.pack(side="left", padx=10)

    btn2 = tk.Button(
        frame, text="Decline", bg="#f44336", fg="white",
        width=14, font=("Segoe UI", 10, "bold"), command=reject
    )
    btn2.pack(side="left", padx=10)

    def update_language(*_):
        code = "es" if language_var.get() == "Español" else "en"
        set_language(code)
        window.title(translate("ethical_title"))
        title.configure(text="⚠️ " + translate("ethical_heading"))
        text.configure(text=translate("ethical_text"))
        language_label.configure(text=translate("language") + ":")
        btn1.configure(text=translate("accept"))
        btn2.configure(text=translate("decline"))

    language_var.trace_add("write", update_language)

    window.mainloop()
    return accepted["ok"]


# ---------- Utilities ----------
def has_lower(s): return any(c.islower() for c in s)
def has_upper(s): return any(c.isupper() for c in s)
def has_symbol(s): return any(not c.isalnum() for c in s)

def complexity_score_simple(pw: str) -> int:
    score, ln = 0, len(pw)
    lowers, uppers, symbols, digits = has_lower(pw), has_upper(pw), has_symbol(pw), any(c.isdigit() for c in pw)
    variety = sum([lowers, uppers, symbols, digits])
    score += min(20, ln * 5)
    score += variety * 20
    return max(0, min(100, score))

def generate_suggestions(pw: str) -> list[str]:
    s = []
    if get_language() == "es":
        if len(pw) < 12: s.append("Aumenta la longitud (mínimo 12 caracteres).")
        if not has_lower(pw): s.append("Añade letras minúsculas.")
        if not has_upper(pw): s.append("Añade letras mayúsculas.")
        if not any(c.isdigit() for c in pw): s.append("Añade números.")
        if not has_symbol(pw): s.append("Añade símbolos especiales (!,@,#, etc.).")
        if not s: s.append("Contraseña fuerte. Considera usar un gestor de contraseñas.")
    else:
        if len(pw) < 12: s.append("Increase length (minimum 12 characters).")
        if not has_lower(pw): s.append("Add lowercase letters.")
        if not has_upper(pw): s.append("Add uppercase letters.")
        if not any(c.isdigit() for c in pw): s.append("Add numbers.")
        if not has_symbol(pw): s.append("Add special symbols (!,@,#, etc.).")
        if not s: s.append("Strong password — good job. Consider using a password manager.")
    return s


# ---------- Brute Force Estimator ----------
def estimate_bruteforce_time(pw: str, return_seconds_for=None):
    charset_size = 0
    if has_lower(pw): charset_size += 26
    if has_upper(pw): charset_size += 26
    if any(c.isdigit() for c in pw): charset_size += 10
    if has_symbol(pw): charset_size += 32
    if charset_size == 0: charset_size = 1

    length = max(1, len(pw))
    # Use a logarithmic estimate because 94**10000 is an enormous integer
    # and converting it to float can overflow.
    log2_combinations = length * math.log2(charset_size)
    combinations_per_profile = {}
    for label, rate in {
        "Home PC (~1M/sec)": 1e6,
        "High-end GPU (~1B/sec)": 1e9,
        "Supercomputer (~1T/sec)": 1e12,
    }.items():
        log2_seconds = log2_combinations - math.log2(rate)
        if log2_seconds > 1023:
            combinations_per_profile[label] = float("inf")
        else:
            combinations_per_profile[label] = math.pow(2.0, log2_seconds)

    profiles = {
        "Home PC (~1M/sec)": 1e6,
        "High-end GPU (~1B/sec)": 1e9,
        "Supercomputer (~1T/sec)": 1e12
    }

    def human_time(seconds: float) -> str:
        if math.isinf(seconds):
            return "effectively beyond practical estimates"
        if seconds < 1:
            return f"{seconds*1000:.2f} ms"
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
        millennia = years / 1000
        return f"{millennia:.2f} millennia"

    results = combinations_per_profile

    if return_seconds_for:
        return results.get(return_seconds_for, None)

    lines = []
    for label in profiles.keys():
        lines.append(f"{label}: {human_time(results[label])}")
    return "\n".join(lines)


# ---------- Cryptography ----------
CRYPTO_AVAILABLE = True

def caesar_encrypt(txt, shift=3):
    return ''.join(
        chr((ord(c) - 97 + shift) % 26 + 97) if 'a' <= c <= 'z'
        else chr((ord(c) - 65 + shift) % 26 + 65) if 'A' <= c <= 'Z'
        else c for c in txt
    )

def caesar_decrypt(txt, shift=3): return caesar_encrypt(txt, -shift)

def xor_encrypt(txt, key):
    if not key:
        raise ValueError("Key required for XOR.")
    p, k = txt.encode(), key.encode()
    out = bytes([p[i] ^ k[i % len(k)] for i in range(len(p))])
    return base64.b64encode(out).decode()

def xor_decrypt(cipher_b64, key):
    try:
        if not key:
            raise ValueError("Key required for XOR.")
        data = base64.b64decode(cipher_b64, validate=True)
        k = key.encode()
        out = bytes([data[i] ^ k[i % len(k)] for i in range(len(data))])
        return out.decode("utf-8")
    except Exception as exc:
        raise ValueError("Invalid XOR input or UTF-8 content.") from exc

def aes_encrypt(txt, key, key_size=32):
    return aes_encrypt_text(txt, key, key_size)


def aes_decrypt(cipher_b64, key):
    return aes_decrypt_text(cipher_b64, key)


# ---------- Main App ----------
class CyberShieldApp(tb.Window):
    def __init__(self):
        super().__init__(themename='superhero')
        self.title(translate("app_title"))
        self.geometry('1150x850')
        self.minsize(1050, 750)
        self.create_main_cards()

    def create_main_cards(self):
        for child in self.winfo_children():
            child.destroy()

        language_row = tb.Frame(self)
        language_row.pack(anchor="ne", padx=20, pady=(8, 0))
        tb.Label(language_row, text=translate("language") + ":").pack(side="left")
        language_var = StringVar(value="Español" if get_language() == "es" else "English")
        language_combo = tb.Combobox(
            language_row,
            textvariable=language_var,
            values=("English", "Español"),
            state="readonly",
            width=12,
        )
        language_combo.pack(side="left", padx=(6, 0))

        def change_language(*_):
            set_language("es" if language_var.get() == "Español" else "en")
            self.title(translate("app_title"))
            self.create_main_cards()

        language_var.trace_add("write", change_language)

        tb.Label(self, text='🛡️ ' + translate("app_heading"),
                 font=('Segoe UI', 22, 'bold')).pack(pady=(10, 4))
        tb.Label(self,
                 text='⚠️ ' + translate("app_warning"),
                 bootstyle=WARNING, font=('Segoe UI', 12, 'bold')).pack(pady=(0, 6))
        tb.Label(self, text='CREATED BY AJULIAN SEC - ADRIA JULIAN',
                 font=('Segoe UI', 16, 'bold italic'), bootstyle=INFO).pack(pady=(0, 12))

        card = tb.Labelframe(self, text=translate("security_tools"), bootstyle=PRIMARY, padding=16)
        card.pack(fill='x', padx=20, pady=10)

        tb.Button(card, text='🔐 ' + translate("password_checker"), bootstyle=SUCCESS,
                  padding=(12, 8), command=self.open_pw_checker).pack(side='left', expand=True, padx=10)
        tb.Button(card, text='🧩 ' + translate("encrypt_text"), bootstyle=INFO,
                  padding=(12, 8), command=lambda: EncryptDialog(self, 'encrypt')).pack(side='left', expand=True, padx=10)
        tb.Button(card, text='🧮 ' + translate("decrypt_text"), bootstyle=SECONDARY,
                  padding=(12, 8), command=lambda: EncryptDialog(self, 'decrypt')).pack(side='left', expand=True, padx=10)
        tb.Button(card, text='📁 ' + translate("file_crypto"), bootstyle=WARNING,
                  padding=(12, 8), command=self.open_file_crypto).pack(side='left', expand=True, padx=10)

        info = tb.Labelframe(self, text=translate("how_it_works"), bootstyle=INFO, padding=16)
        info.pack(fill='x', padx=20, pady=10)
        tb.Label(info, text=(
            "• Checks password complexity and strength.\n"
            "• Encrypts / Decrypts text using Caesar, XOR, and AES-128/256 (if available).\n"
            "• Educational or defensive auditing use only — Do not use on others' data."
        ), justify='left', wraplength=1000).pack(anchor='w')

        sec = tb.Labelframe(self, text=translate("security_practices"), bootstyle=SUCCESS, padding=16)
        sec.pack(fill='x', padx=20, pady=10)
        for g in [
            "Use at least 12 characters.",
            "Combine uppercase and lowercase letters.",
            "Include numbers and symbols.",
            "Avoid common words or simple sequences.",
            "Do not reuse passwords across accounts.",
            "Use a password manager for strong keys."
        ]:
            tb.Label(sec, text="• " + g, wraplength=1000, justify='left').pack(anchor='w', pady=2)

    def open_pw_checker(self):
        dlg = tb.Toplevel(self)
        dlg.title(translate("password_checker"))
        dlg.geometry('900x700')
        dlg.minsize(850, 650)
        dlg.resizable(True, True)

        card = tb.Labelframe(dlg, text=translate("password_checker"), bootstyle=INFO, padding=20)
        card.pack(fill='both', expand=True, padx=16, pady=16)

        tb.Label(card, text=translate("enter_password"), font=('Segoe UI', 12)).pack(anchor='w', pady=6)
        pw_var = StringVar()
        tb.Entry(card, textvariable=pw_var, show='*', width=80).pack(anchor='w', pady=4)

        ctrl_frame = tb.Frame(card)
        ctrl_frame.pack(anchor='w', pady=(6, 2), fill='x')

        tb.Label(ctrl_frame, text=translate("attack_profile"), font=('Segoe UI', 10, 'bold')).pack(side='left')
        profile_var = StringVar(value='High-end GPU (~1B/sec)')
        profiles_list = ['Home PC (~1M/sec)', 'High-end GPU (~1B/sec)', 'Supercomputer (~1T/sec)']
        tb.Combobox(ctrl_frame, textvariable=profile_var, values=profiles_list, state='readonly', width=35).pack(side='left', padx=8)

        show_all_var = BooleanVar(value=False)
        tb.Checkbutton(ctrl_frame, text=translate("show_all_profiles"), variable=show_all_var, bootstyle="info-round-toggle").pack(side='left', padx=12)

        meter = tb.Progressbar(card, mode='determinate', maximum=100, length=800)
        meter.pack(anchor='w', pady=8)

        lbl_strength = tb.Label(card, text=translate("strength") + ': —', font=('Segoe UI', 11, 'bold'))
        lbl_strength.pack(anchor='w', pady=4)
        lbl_suggestions = tb.Label(card, text=translate("suggestions") + ':', wraplength=850, justify='left')
        lbl_suggestions.pack(anchor='w', pady=4)

        lbl_estimate = tb.Label(card, text=translate("estimated_time") + ': —', font=('Segoe UI', 11), justify='left')
        lbl_estimate.pack(anchor='w', pady=(6, 2))

        def approx_seconds_for_profile(pw_local, profile_label):
            return estimate_bruteforce_time(pw_local, return_seconds_for=profile_label)

        def update_pw(*_):
            pw = pw_var.get() or ""
            score = complexity_score_simple(pw)
            meter['value'] = score

            style = 'danger' if score < 30 else 'warning' if score < 50 else 'info' if score < 80 else 'success'

            if pw:
                sel_profile = profile_var.get()
                seconds_selected = approx_seconds_for_profile(pw, sel_profile)
                if seconds_selected is None:
                    final_style = style
                else:
                    if seconds_selected < 60:
                        final_style = 'danger'
                    elif seconds_selected < 3600:
                        final_style = 'warning'
                    elif seconds_selected < 86400*30:
                        final_style = 'secondary'
                    elif seconds_selected < 86400*365*10:
                        final_style = 'info'
                    else:
                        final_style = 'success'
            else:
                final_style = style

            meter.config(bootstyle=final_style)
            lbl_strength.config(bootstyle=final_style)
            strength_labels = (
                ("Very Weak", "Weak", "Medium", "Strong", "Very Strong")
                if get_language() == "en"
                else ("Muy débil", "Débil", "Media", "Fuerte", "Muy fuerte")
            )
            lbl_strength.config(text=f'{translate("strength")}: {strength_labels[min(score//20,4)]}')

            sugg = "\n- " + "\n- ".join(generate_suggestions(pw))
            lbl_suggestions.config(text=translate("suggestions") + ':' + sugg)

            if not pw:
                lbl_estimate.config(text=translate("estimated_time") + ': —')
            else:
                all_text = estimate_bruteforce_time(pw)
                if show_all_var.get():
                    lbl_estimate.config(text=f'{translate("estimated_time")}:\n{all_text}')
                else:
                    sel = profile_var.get()
                    secs = approx_seconds_for_profile(pw, sel)
                    def human_time_single(s):
                        if s is None:
                            return "N/A"
                        if math.isinf(s):
                            return (
                                "más allá de estimaciones prácticas"
                                if get_language() == "es"
                                else "effectively beyond practical estimates"
                            )
                        if s < 1:
                            return f"{s*1000:.2f} ms"
                        if s < 60:
                            return f"{s:.2f} seconds"
                        minutes = s / 60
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
                        return f"{years/1000:.2f} millennia"
                    lbl_estimate.config(text=f'{translate("estimated_time")} ({sel}): {human_time_single(secs)}')

        pw_var.trace_add('write', update_pw)
        profile_var.trace_add('write', update_pw)
        show_all_var.trace_add('write', update_pw)
        update_pw()

        tb.Button(card, text=translate("close"), bootstyle=SECONDARY, command=dlg.destroy).pack(anchor='e', pady=8)

    def open_file_crypto(self):
        dlg = tb.Toplevel(self)
        dlg.title(translate("file_crypto"))
        dlg.geometry("620x280")
        dlg.resizable(False, False)

        frame = tb.Frame(dlg, padding=20)
        frame.pack(fill="both", expand=True)
        source_var = StringVar()
        password_var = StringVar()
        mode_var = StringVar(value="encrypt")

        tb.Label(frame, text=translate("source_file")).grid(row=0, column=0, sticky="w", pady=8)
        tb.Entry(frame, textvariable=source_var, width=55).grid(row=0, column=1, sticky="ew")
        tb.Button(
            frame,
            text=translate("browse"),
            bootstyle=SECONDARY,
            command=lambda: source_var.set(filedialog.askopenfilename() or source_var.get()),
        ).grid(row=0, column=2, padx=6)

        tb.Label(frame, text=translate("password")).grid(row=1, column=0, sticky="w", pady=8)
        tb.Entry(frame, textvariable=password_var, show="*", width=55).grid(row=1, column=1, columnspan=2, sticky="ew")

        tb.Label(frame, text=translate("operation")).grid(row=2, column=0, sticky="w", pady=8)
        tb.Radiobutton(frame, text=translate("encrypt"), variable=mode_var, value="encrypt", bootstyle="success-toolbutton").grid(
            row=2, column=1, sticky="w"
        )
        tb.Radiobutton(frame, text=translate("decrypt"), variable=mode_var, value="decrypt", bootstyle="secondary-toolbutton").grid(
            row=2, column=2, sticky="w"
        )

        def execute():
            source = source_var.get().strip()
            password = password_var.get()
            if not source or not password:
                Messagebox.show_error(translate("select_source"), title=translate("error"))
                return
            source_path = Path(source)
            destination_text = filedialog.asksaveasfilename(
                title=translate("choose_output"),
                initialfile=(
                    source_path.name + ".cyber"
                    if mode_var.get() == "encrypt"
                    else source_path.stem
                ),
            )
            if not destination_text:
                return
            destination = Path(destination_text)
            if destination.exists():
                confirmed = Messagebox.yesno(
                    translate("overwrite_question", destination),
                    title=translate("confirm_overwrite"),
                )
                if confirmed in ("No", "No ", "No") or str(confirmed).lower() in ("no", "cancel"):
                    return
            try:
                if mode_var.get() == "encrypt":
                    aes_encrypt_file(source_path, destination, password, overwrite=True)
                else:
                    aes_decrypt_file(source_path, destination, password, overwrite=True)
                Messagebox.show_info(f'{translate("completed")} {destination}', title=translate("success"))
            except Exception as exc:
                Messagebox.show_error(str(exc), title=translate("error"))

        tb.Button(frame, text=translate("execute"), bootstyle=SUCCESS, command=execute).grid(
            row=3, column=1, columnspan=2, pady=18, sticky="e"
        )


# ---------- Encryption / Decryption Dialog ----------
class EncryptDialog(tb.Toplevel):
    def __init__(self, parent, mode):
        super().__init__(parent)
        self.title(translate("encrypt_text") if mode == 'encrypt' else translate("decrypt_text"))
        self.geometry('800x580')
        self.minsize(700, 520)
        self.mode = mode

        frm = tb.Frame(self, padding=12)
        frm.pack(fill='both', expand=True)
        frm.columnconfigure(1, weight=1)
        frm.rowconfigure(3, weight=1)

        tb.Label(frm, text=translate("algorithm")).grid(row=0, column=0, sticky='w')
        algo_opts = ['Caesar', 'XOR']
        if CRYPTO_AVAILABLE: algo_opts += ['AES-128', 'AES-256']
        self.algo = StringVar(value=algo_opts[-1])
        tb.Combobox(frm, textvariable=self.algo, values=algo_opts, state='readonly').grid(row=0, column=1, sticky='ew', pady=4)

        tb.Label(frm, text=translate("text")).grid(row=1, column=0, sticky='nw')
        self.txt_in = scrolledtext.ScrolledText(frm, height=8)
        self.txt_in.grid(row=1, column=1, sticky='nsew', pady=6)

        tb.Label(frm, text=translate("key_parameter")).grid(row=2, column=0, sticky='w', pady=6)
        self.key = tb.Entry(frm)
        self.key.grid(row=2, column=1, sticky='ew')

        tb.Label(frm, text=translate("result")).grid(row=3, column=0, sticky='nw', pady=6)
        self.txt_out = scrolledtext.ScrolledText(frm, height=8, state='normal')
        self.txt_out.grid(row=3, column=1, sticky='nsew')

        tb.Button(frm, text=translate("execute"), bootstyle=SUCCESS, command=self.run).grid(row=4, column=1, sticky='e', pady=8)

    def run(self):
        algo = self.algo.get()
        key = self.key.get()
        text = self.txt_in.get('1.0', 'end')
        if text.endswith('\n'):
            text = text[:-1]
        if not text:
            Messagebox.show_error(translate("please_enter_text"), title=translate("error"))
            return

        try:
            if algo == 'Caesar':
                try:
                    shift = int(key) if key else 3
                except ValueError:
                    raise ValueError(translate("invalid_caesar"))
                result = caesar_encrypt(text, shift) if self.mode == 'encrypt' else caesar_decrypt(text, shift)
            elif algo == 'XOR':
                if not key:
                    raise ValueError(translate("key_required_xor"))
                result = xor_encrypt(text, key) if self.mode == 'encrypt' else xor_decrypt(text, key)
            elif algo.startswith('AES'):
                if not CRYPTO_AVAILABLE:
                    raise RuntimeError('AES not available.')
                if not key:
                    raise ValueError(translate("key_required_aes"))
                key_size = 32 if algo == 'AES-256' else 16
                result = aes_encrypt(text, key, key_size) if self.mode == 'encrypt' else aes_decrypt(text, key)
            else:
                raise ValueError('Unknown algorithm.')
        except Exception as e:
            Messagebox.show_error(str(e), title='Error')
            return

        self.txt_out.delete('1.0', 'end')
        self.txt_out.insert('end', result)


# ---------- Run App ----------
def main():
    if ethical_warning():
        app = CyberShieldApp()
        app.mainloop()


if __name__ == '__main__':
    main()


