"""Shared team settings loaded by every Flask service."""
from pathlib import Path


_CONFIG_FILE = Path(__file__).resolve().parents[1] / "team.properties"
_SETTINGS = {
    key.strip(): value.strip()
    for line in _CONFIG_FILE.read_text(encoding="utf-8").splitlines()
    if line.strip() and not line.lstrip().startswith("#")
    for key, value in [line.split("=", 1)]
}

TEAM_NUMBER = int(_SETTINGS["TEAM_NUMBER"])
