"""Shared team settings loaded by every Flask service."""
import os
from pathlib import Path


_PROJECT_ROOT = Path(__file__).resolve().parents[1]


def load_service_env(service_directory):
    """Return environment settings with a service-local .env as fallback."""
    settings = dict(os.environ)
    env_file = Path(service_directory) / ".env"
    if env_file.exists():
        for line in env_file.read_text(encoding="utf-8").splitlines():
            if line.strip() and not line.lstrip().startswith("#") and "=" in line:
                key, value = line.split("=", 1)
                settings.setdefault(key.strip(), value.strip())
    return settings


_CONFIG_FILE = _PROJECT_ROOT / "team.properties"
_SETTINGS = {
    key.strip(): value.strip()
    for line in _CONFIG_FILE.read_text(encoding="utf-8").splitlines()
    if line.strip() and not line.lstrip().startswith("#")
    for key, value in [line.split("=", 1)]
}

TEAM_NUMBER = int(_SETTINGS["TEAM_NUMBER"])
