"""
First-run license activation dialog for RecapUpgrade.

Shown once on a frozen build when no valid license exists.  It displays the
machine ID (to copy and send to the developer) and a field to paste the
license key the developer generated.
"""
from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, ttk

from license_core import is_licensed, machine_id, save_license, validate_license_key


class LicenseDialog(tk.Tk):
    """Modal activation dialog.  ``result`` is True when activation succeeded."""

    def __init__(self) -> None:
        super().__init__()
        self.title("RecapUpgrade — License Activation")
        self.resizable(False, False)
        self.result = False
        self._mid = machine_id()

        self._build()

        # Realise geometry before centring, then bring the window to the front.
        self.deiconify()
        self.update_idletasks()
        self._center()
        self.lift()
        self.focus_force()

        self.protocol("WM_DELETE_WINDOW", self._on_close)
        self.mainloop()

    # ------------------------------------------------------------------ build
    def _build(self) -> None:
        # Outer container with padding
        outer = tk.Frame(self, bg="#ffffff")
        outer.pack(fill="both", expand=True, padx=24, pady=20)

        # Header area
        header = tk.Frame(outer, bg="#ffffff")
        header.pack(fill="x", pady=(0, 20))

        icon_label = tk.Label(header, text="🔒", font=("Segoe UI Emoji", 32), bg="#ffffff")
        icon_label.pack(side="left", padx=(0, 16))

        title_frame = tk.Frame(header, bg="#ffffff")
        title_frame.pack(side="left", fill="x", expand=True)

        ttk.Label(
            title_frame,
            text="RecapUpgrade License Activation",
            font=("Segoe UI Semibold", 16),
            foreground="#1f2937",
        ).pack(anchor="w")
        ttk.Label(
            title_frame,
            text="Activate your copy to unlock video narration & subtitles",
            font=("Segoe UI", 10),
            foreground="#6b7280",
        ).pack(anchor="w", pady=(2, 0))

        # Divider
        ttk.Separator(outer, orient="horizontal").pack(fill="x", pady=(0, 16))

        # Machine ID section
        mid_frame = tk.Frame(outer, bg="#ffffff")
        mid_frame.pack(fill="x", pady=(0, 12))

        tk.Label(mid_frame, text="Machine ID", font=("Segoe UI", 10, "bold"),
                 foreground="#374151").pack(anchor="w")
        mid_inner = tk.Frame(mid_frame, bg="#ffffff")
        mid_inner.pack(fill="x", pady=(4, 0))
        self.mid_var = tk.StringVar(value=self._mid)
        mid_entry = tk.Entry(mid_inner, textvariable=self.mid_var, state="readonly",
                            font=("Consolas", 12), relief="solid", bd=1,
                            bg="#f9fafb", fg="#111827")
        mid_entry.pack(side="left", fill="x", expand=True, ipady=8)
        copy_btn = tk.Button(mid_inner, text="Copy", font=("Segoe UI", 9),
                            bg="#374151", fg="#ffffff", relief="flat",
                            padx=12, pady=8, cursor="hand2",
                            command=self._copy_mid)
        copy_btn.pack(side="right", padx=(8, 0))

        # License key section
        key_frame = tk.Frame(outer, bg="#ffffff")
        key_frame.pack(fill="x", pady=(0, 16))

        tk.Label(key_frame, text="License Key", font=("Segoe UI", 10, "bold"),
                 foreground="#374151").pack(anchor="w")
        key_inner = tk.Frame(key_frame, bg="#ffffff")
        key_inner.pack(fill="x", pady=(4, 0))
        self.key_var = tk.StringVar()
        key_entry = tk.Entry(key_inner, textvariable=self.key_var,
                            font=("Consolas", 12), relief="solid", bd=1,
                            bg="#ffffff", fg="#111827")
        key_entry.pack(side="left", fill="x", expand=True, ipady=8)
        key_entry.focus_set()
        key_entry.bind("<Return>", lambda _e: self._activate())

        activate_btn = tk.Button(key_inner, text="Activate", font=("Segoe UI", 10, "bold"),
                                bg="#2563eb", fg="#ffffff", relief="flat",
                                padx=16, pady=8, cursor="hand2",
                                command=self._activate)
        activate_btn.pack(side="right", padx=(8, 0))

        # Hint label
        tk.Label(mid_frame, text="Format: RU-XXXX-XXXX-XXXX-XXXX  (dashes optional)",
                font=("Segoe UI", 9), foreground="#9ca3af").pack(anchor="w", pady=(4, 0))

        # Button area
        btn_frame = tk.Frame(outer, bg="#ffffff")
        btn_frame.pack(fill="x", pady=(16, 0))
        exit_btn = tk.Button(btn_frame, text="Exit", font=("Segoe UI", 10),
                            bg="#f3f4f6", fg="#374151", relief="flat",
                            padx=16, pady=8, cursor="hand2",
                            command=self._on_close)
        exit_btn.pack(side="right")

    # ------------------------------------------------------------------ actions
    def _copy_mid(self) -> None:
        self.clipboard_clear()
        self.clipboard_append(self._mid)
        # Visual feedback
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
                "Invalid license key for this machine.\n"
                "Make sure you copied the Machine ID exactly "
                "and requested a key for it.",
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
