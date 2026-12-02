"""Small one-time pairing window for the bundled PC companion."""

import secrets
import tkinter as tk
from tkinter import messagebox, ttk

from live import load_pairing, save_pairing
from webhook_client import WebhookClient


def main():
    window = tk.Tk()
    window.title("Audio Light Sync – PC koppeln")
    window.resizable(False, False)
    frame = ttk.Frame(window, padding=18)
    frame.grid(sticky="nsew")
    ttk.Label(frame, text="Webhook-Adresse aus Home Assistant einfügen:").grid(
        row=0, column=0, columnspan=2, sticky="w")
    address = ttk.Entry(frame, width=74, show="•")
    address.grid(row=1, column=0, columnspan=2, pady=(8, 12), sticky="ew")
    legacy = tk.BooleanVar(value=False)
    try:
        _, stored_legacy = load_pairing()
        legacy.set(stored_legacy)
    except (OSError, KeyError, ValueError):
        pass
    ttk.Checkbutton(frame, text="Ältere lokale CA (nur wenn erforderlich)",
                    variable=legacy).grid(row=2, column=0, columnspan=2, sticky="w")

    def save():
        url = address.get().strip()
        try:
            WebhookClient(url, legacy_ca=legacy.get()).post(
                {"protocol": 1, "kind": "poll", "session": secrets.token_hex(16), "sequence": 0})
            save_pairing(url, legacy.get())
        except Exception as exc:
            # Do not include the secret URL in the error message.
            messagebox.showerror("Kopplung fehlgeschlagen",
                                 f"Adresse, Netzwerk oder Zertifikat prüfen ({type(exc).__name__}).",
                                 parent=window)
            return
        messagebox.showinfo("Kopplung", "PC mit Home Assistant gekoppelt.", parent=window)
        window.destroy()

    ttk.Button(frame, text="Koppeln", command=save).grid(row=3, column=1, pady=(16, 0), sticky="e")
    address.focus_set()
    window.mainloop()


if __name__ == "__main__":
    main()
