"""RecapUpgrade License Key Generator.

Developer tool: enter a customer's Machine ID and this generates the matching
license key.  Records (machine ID, key, date) are saved to records.json next
to this script so you can re-send keys later.

Usage:
    py -3.12 key_generator/key_generator.py
"""
from __future__ import annotations

import datetime
import json
import tkinter as tk
from tkinter import messagebox, ttk
from pathlib import Path

# Allow running from source: make app/ importable.
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
APP_DIR = ROOT / "app"
for p in (str(ROOT), str(APP_DIR)):
    if p not in sys.path:
        sys.path.insert(0, p)

from app.license_core import DEVELOPER_SECRET, generate_license_key, machine_id  # noqa: E402

RECORDS_FILE = HERE / "records.json"


# ---------------------------------------------------------------------------
# Key generator UI
# ---------------------------------------------------------------------------
class KeyGenerator(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("RecapUpgrade — License Key Generator")
        self.resizable(False, False)
        self._build()
        self._center()
        self._load_records()

    # ------------------------------------------------------------------ build
    def _build(self) -> None:
        frame = ttk.Frame(self, padding=16)
        frame.pack(fill="both", expand=True)

        ttk.Label(
            frame,
            text="RecapUpgrade License Key Generator",
            font=("Segoe UI Semibold", 12),
        ).pack(anchor="w", pady=(0, 4))
        ttk.Label(
            frame,
            text="Paste the customer's Machine ID below to generate their "
                 "license key. The key is cryptographically bound to that ID.",
            wraplength=460,
            justify="left",
        ).pack(anchor="w", pady=(0, 12))

        # Machine ID input
        ttk.Label(frame, text="Machine ID:").pack(anchor="w")
        mid_row = ttk.Frame(frame)
        mid_row.pack(fill="x", pady=(0, 8))
        self.mid_var = tk.StringVar()
        ttk.Entry(mid_row, textvariable=self.mid_var, width=40).pack(
            side="left", fill="x", expand=True
        )
        ttk.Button(mid_row, text="Generate", width=10, command=self._generate).pack(
            side="left", padx=(6, 0)
        )

        # Your own machine ID (for testing)
        own_row = ttk.Frame(frame)
        own_row.pack(fill="x", pady=(0, 12))
        ttk.Button(
            own_row, text="Copy my Machine ID", command=self._copy_own_mid
        ).pack(side="left")
        ttk.Label(
            own_row,
            text="  ·  Your machine ID: " + machine_id(),
            foreground="#666666",
            font=("Segoe UI", 8),
        ).pack(side="left", padx=(10, 0))

        # Generated key
        ttk.Label(frame, text="License Key:").pack(anchor="w")
        key_row = ttk.Frame(frame)
        key_row.pack(fill="x", pady=(0, 12))
        self.key_var = tk.StringVar()
        ttk.Entry(key_row, textvariable=self.key_var, width=40, state="readonly").pack(
            side="left", fill="x", expand=True
        )
        ttk.Button(key_row, text="Copy", width=6, command=self._copy_key).pack(
            side="left", padx=(6, 0)
        )

        # Notes
        ttk.Label(frame, text="Notes (optional):").pack(anchor="w")
        self.notes_var = tk.StringVar()
        ttk.Entry(frame, textvariable=self.notes_var, width=40).pack(
            anchor="w", pady=(0, 12), fill="x"
        )

        # Save + records
        btn_row = ttk.Frame(frame)
        btn_row.pack(fill="x", pady=(0, 10))
        ttk.Button(btn_row, text="Save Record", width=12, command=self._save_record).pack(
            side="left"
        )
        ttk.Button(btn_row, text="Clear", width=8, command=self._clear).pack(
            side="left", padx=(6, 0)
        )

        # Records list
        ttk.Label(frame, text="Saved Records:").pack(anchor="w")
        list_frame = ttk.Frame(frame)
        list_frame.pack(fill="both", expand=True, pady=(4, 0))
        cols = ("date", "machine_id", "license_key", "notes")
        self.tree = ttk.Treeview(list_frame, columns=cols, show="headings", height=6)
        self.tree.heading("date", text="Date")
        self.tree.heading("machine_id", text="Machine ID")
        self.tree.heading("license_key", text="License Key")
        self.tree.heading("notes", text="Notes")
        self.tree.column("date", width=130)
        self.tree.column("machine_id", width=130)
        self.tree.column("license_key", width=130)
        self.tree.column("notes", width=120)
        vsb = ttk.Scrollbar(list_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)
        self.tree.pack(side="left", fill="both", expand=True)
        vsb.pack(side="right", fill="y")

        # Secret warning
        ttk.Label(
            frame,
            text=f"Developer secret embedded: {DEVELOPER_SECRET}",
            font=("Segoe UI", 7),
            foreground="#990000",
        ).pack(anchor="w", pady=(10, 0))

    # ------------------------------------------------------------------ actions
    def _generate(self) -> None:
        mid = self.mid_var.get().strip()
        if not mid:
            messagebox.showwarning("Key Generator", "Please enter a Machine ID.")
            return
        # Normalize: accept with or without dashes / RU- prefix
        clean = mid.replace("-", "").upper()
        if clean.startswith("RU"):
            clean = clean[2:]
        if len(clean) != 16:
            messagebox.showerror(
                "Key Generator",
                "Machine ID must be 16 hex chars (e.g. RU-XXXX-XXXX-XXXX-XXXX).",
            )
            return
        key = generate_license_key(mid)
        self.key_var.set(key)

    def _copy_key(self) -> None:
        key = self.key_var.get()
        if key:
            self.clipboard_clear()
            self.clipboard_append(key)
            self.bell()

    def _copy_own_mid(self) -> None:
        self.clipboard_clear()
        self.clipboard_append(machine_id())
        self.bell()

    def _save_record(self) -> None:
        mid = self.mid_var.get().strip()
        key = self.key_var.get().strip()
        notes = self.notes_var.get().strip()
        if not mid or not key:
            messagebox.showwarning("Key Generator", "Generate a key first.")
            return
        record = {
            "date": datetime.datetime.utcnow().isoformat() + "Z",
            "machine_id": mid.replace("-", "").upper(),
            "license_key": key.replace("-", "").upper(),
            "notes": notes,
        }
        records = self._load_records_file()
        records.append(record)
        try:
            RECORDS_FILE.write_text(
                json.dumps(records, indent=2), encoding="utf-8"
            )
        except OSError as exc:
            messagebox.showerror("Key Generator", f"Could not save records: {exc}")
            return
        self._load_records()
        messagebox.showinfo("Key Generator", "Record saved.")

    def _clear(self) -> None:
        self.mid_var.set("")
        self.key_var.set("")
        self.notes_var.set("")

    # ------------------------------------------------------------------ records
    def _load_records_file(self) -> list[dict]:
        try:
            return json.loads(RECORDS_FILE.read_text(encoding="utf-8"))
        except Exception:
            return []

    def _load_records(self) -> None:
        for item in self.tree.get_children():
            self.tree.delete(item)
        for rec in self._load_records_file():
            self.tree.insert(
                "", "end",
                values=(
                    rec.get("date", ""),
                    rec.get("machine_id", ""),
                    rec.get("license_key", ""),
                    rec.get("notes", ""),
                ),
            )

    # ------------------------------------------------------------------ helpers
    def _center(self) -> None:
        self.update_idletasks()
        w = self.winfo_width()
        h = self.winfo_height()
        x = (self.winfo_screenwidth() // 2) - (w // 2)
        y = (self.winfo_screenheight() // 2) - (h // 2)
        self.geometry(f"{w}x{h}+{x}+{y}")


def main() -> None:
    app = KeyGenerator()
    app.mainloop()


if __name__ == "__main__":
    main()
