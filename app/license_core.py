"""License core for RecapUpgrade.

Generates a stable per-machine ID and issues/validates license keys that are
cryptographically bound to that machine.  A developer with the private secret
can generate a key for any machine ID; a user cannot forge a key without the
secret.

The same :data:`DEVELOPER_SECRET` must be embedded in both the shipped app and
the key-generator tool.  ROTATE BEFORE SHIPPING.
"""
from __future__ import annotations

import hashlib
import hmac
import json
import os
import subprocess
import uuid
from pathlib import Path

from dotenv import load_dotenv
from app_paths import data_root

# ---------------------------------------------------------------------------
# Developer secret (shared with the key generator).  ROTATE BEFORE SHIPPING.
# ---------------------------------------------------------------------------
# Load .env so the shipped .exe and local dev both have the secret available.
load_dotenv()
# Fallback default for shipped builds; override with RECAP_LICENSE_SECRET env var or .env.
# ROTATE BEFORE PRODUCTION SHIPPING — do not commit to GitHub.
DEVELOPER_SECRET = os.environ.get("RECAP_LICENSE_SECRET") or "recap-upgrade-v2-license-secret-rotate-me"

LICENSE_FILE_NAME = "license.json"


# ---------------------------------------------------------------------------
# Machine ID
# ---------------------------------------------------------------------------
def _run(cmd: str) -> str:
    """Run a shell command and return stripped stdout, or ``""`` on failure."""
    try:
        out = subprocess.check_output(
            cmd, shell=True, stderr=subprocess.DEVNULL, timeout=8
        )
        return out.decode("utf-8", errors="ignore").strip()
    except Exception:
        return ""


def _first_non_header_line(output: str) -> str:
    """Return the first meaningful data line from a wmic/reg query output.

    wmic / reg query outputs look like:

        UUID
        C8FB....      <- actual value

    or blank lines.  We skip header lines and blank lines.
    """
    for line in output.splitlines():
        line = line.strip()
        if not line:
            continue
        # Skip common wmic/reg header words
        if line.lower() in {"uuid", "serialnumber", "machineguid", "name", "value"}:
            continue
        # Skip reg query separator lines like "---------------------------"
        if set(line) <= set("- HKEY"):
            continue
        return line
    return ""


def _machine_parts() -> list[str]:
    parts: list[str] = []
    parts.append(_first_non_header_line(_run("wmic csproduct get uuid")))          # system UUID
    parts.append(_first_non_header_line(_run("wmic volume get serialnumber")))     # disk serials
    parts.append(str(uuid.getnode()))                                              # MAC address
    parts.append(
        _first_non_header_line(
            _run(r'reg query "HKEY_LOCAL_MACHINE\SOFTWARE\Microsoft\Cryptography" /v MachineGuid')
        )
    )                                                                              # Windows Crypto GUID
    return parts


def machine_id() -> str:
    """Return a stable, machine-unique ID like ``RU-XXXX-XXXX-XXXX-XXXX``."""
    raw = "|".join(p for p in _machine_parts() if p)
    if not raw:
        # Absolute fallback: use the node MAC address only.
        raw = str(uuid.getnode())
    digest = hashlib.sha256(raw.encode("utf-8")).hexdigest()
    groups = [digest[i : i + 4] for i in range(0, 16, 4)]
    return "RU-" + "-".join(groups).upper()


# ---------------------------------------------------------------------------
# License key
# ---------------------------------------------------------------------------
def generate_license_key(machine_id_value: str) -> str:
    """Issue a license key bound to ``machine_id_value``."""
    mac = hmac.new(
        DEVELOPER_SECRET.encode("utf-8"),
        machine_id_value.encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()
    groups = [mac[i : i + 4] for i in range(0, 16, 4)]
    return "RU-" + "-".join(groups).upper()


def validate_license_key(machine_id_value: str, key: str) -> bool:
    """Return True if ``key`` is valid for ``machine_id_value``."""
    if not key:
        return False
    expected = generate_license_key(machine_id_value).replace("-", "")
    return hmac.compare_digest(expected, key.replace("-", "").upper())


# ---------------------------------------------------------------------------
# Persisted license state
# ---------------------------------------------------------------------------
def license_path() -> Path:
    return data_root() / LICENSE_FILE_NAME


def save_license(machine_id_value: str, key: str) -> None:
    from datetime import datetime

    data = {
        "machine_id": machine_id_value,
        "license_key": key.replace("-", "").upper(),
        "activated_at": datetime.utcnow().isoformat() + "Z",
    }
    p = license_path()
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(data, indent=2), encoding="utf-8")


def load_license() -> dict | None:
    p = license_path()
    if not p.is_file():
        return None
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except Exception:
        return None


def is_licensed() -> bool:
    """True if a valid license is stored for this machine."""
    lic = load_license()
    if not lic:
        return False
    return validate_license_key(lic.get("machine_id", ""), lic.get("license_key", ""))


def clear_license() -> None:
    p = license_path()
    if p.is_file():
        try:
            p.unlink()
        except OSError:
            pass
