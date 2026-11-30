"""First-run license activation dialog for RecapUpgrade.

Shown once on a frozen build when no valid license exists.  It displays the
machine ID (to copy and send to the developer) and a field to paste the
license key the developer generated.
"""
from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, ttk

from license_core import is_licensed, machine_id, save_license, validate_license_key


class LicenseDialog(tk.Toplevel):
    """Modal activation dialog.  ``result`` is True when activation succeeded."""

    def __init__(self, parent: tk.Tk | None = None) -> None:
        # Ensure there is always a root window so Toplevel works correctly
        # even when called before the main App() is constructed.
        if parent is None:
            root = tk.Tk()
            root.withdraw()
            parent = root
            self._owns_root = True
        else:
            self._owns_root = False

        super().__init__(parent)
        self.title("RecapUpgrade — License Activation")
        self.resizable(False, False)
        self.result = False
        self._mid = machine_id()

        self._build()
        self.update_idletasks()          # realise geometry before centering
        self.deiconify()
        self._center()
        self.grab_set()
        self.protocol("WM_DELETE_WINDOW", self._on_close)
        self.wait_window(self)

        if self._owns_root:
            parent.destroy()

    # ------------------------------------------------------------------ build
    def _build(self) -> None:
        frame = ttk.Frame(self, padding=16)
        frame.pack(fill="both", expand=True)

        ttk.Label(
            frame,
            text="RecapUpgrade — License Activation",
            font=("Segoe UI Semibold", 12),
        ).pack(anchor="w", pady=(0, 4))
        ttk.Label(
            frame,
            text="This copy is not activated. Copy your Machine ID and send it "
                 "to the developer to receive a license key.",
            wraplength=420,
            justify="left",
        ).pack(anchor="w", pady=(0, 12))

        # Machine ID
        ttk.Label(frame, text="Machine ID:").pack(anchor="w")
        mid_row = ttk.Frame(frame)
        mid_row.pack(fill="x", pady=(0, 10))
        self.mid_var = tk.StringVar(value=self._mid)
        mid_entry = ttk.Entry(mid_row, textvariable=self.mid_var, state="readonly", width=34)
        mid_entry.pack(side="left", fill="x", expand=True)
        ttk.Button(mid_row, text="Copy", width=6, command=self._copy_mid).pack(side="left", padx=(6, 0))

        # License key
        ttk.Label(frame, text="License Key:").pack(anchor="w")
        key_row = ttk.Frame(frame)
        key_row.pack(fill="x", pady=(0, 14))
        self.key_var = tk.StringVar()
        key_entry = ttk.Entry(key_row, textvariable=self.key_var, width=34)
        key_entry.pack(side="left", fill="x", expand=True)
        key_entry.focus_set()
        key_entry.bind("<Return>", lambda _e: self._activate())

        ttk.Button(key_row, text="Activate", width=10, command=self._activate).pack(side="left", padx=(6, 0))

        # Hint
        ttk.Label(
            frame,
            text="Format: RU-XXXX-XXXX-XXXX-XXXX  (dashes optional)",
            font=("Segoe UI", 8),
            foreground="#666666",
        ).pack(anchor="w", pady=(0, 6))

        btns = ttk.Frame(frame)
        btns.pack(anchor="e", pady=(4, 0))
        ttk.Button(btns, text="Exit", width=8, command=self._on_close).pack(side="right")

    # ------------------------------------------------------------------ actions
    def _copy_mid(self) -> None:
        self.clipboard_clear()
        self.clipboard_append(self._mid)
        self.bell()

    def _activate(self) -> None:
        key = self.key_var.get().strip()
        if not key:
            messagebox.showwarning("License", "Please paste your license key.", parent=self)
            return
        if validate_license_key(self._mid, key):
            save_license(self._mid, key)
            self.result = True
            self.destroy()
        else:
            messagebox.showerror(
                "License",
                "Invalid license key for this machine. Make sure you copied the "
                "Machine ID exactly and requested a key for it.",
                parent=self,
            )

    def _on_close(self) -> None:
        self.result = False
        self.destroy()

    # ------------------------------------------------------------------ helpers
    def _center(self) -> None:
        self.update_idletasks()
        w = self.winfo_width()
        h = self.winfo_height()
        x = (self.winfo_screenwidth() // 2) - (w // 2)
        y = (self.winfo_screenheight() // 2) - (h // 2)
        self.geometry(f"{w}x{h}+{x}+{y}")


def show_license_dialog() -> bool:
    """Show the license dialog and return True if activation succeeded."""
    dlg = LicenseDialog()
    return bool(dlg.result)
