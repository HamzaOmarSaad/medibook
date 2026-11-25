"""Shared team settings loaded by every Flask service."""
import os
from pathlib import Path


_PROJECT_ROOT = Path(__file__).resolve().parents[1]
_LOCAL_ENV_FILE = _PROJECT_ROOT / ".env"
if _LOCAL_ENV_FILE.exists():
    for _line in _LOCAL_ENV_FILE.read_text(encoding="utf-8").splitlines():
        if _line.strip() and not _line.lstrip().startswith("#") and "=" in _line:
            _key, _value = _line.split("=", 1)
            os.environ.setdefault(_key.strip(), _value.strip())

_CONFIG_FILE = _PROJECT_ROOT / "team.properties"
_SETTINGS = {
    key.strip(): value.strip()
    for line in _CONFIG_FILE.read_text(encoding="utf-8").splitlines()
    if line.strip() and not line.lstrip().startswith("#")
    for key, value in [line.split("=", 1)]
}

TEAM_NUMBER = int(_SETTINGS["TEAM_NUMBER"])
