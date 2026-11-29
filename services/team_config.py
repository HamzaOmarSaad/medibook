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


# Auto-load the .env from the current working directory (the service's own folder)
# into os.environ when any service imports this module. Real environment variables
# already set take precedence (setdefault), so this never overrides a CI/CD override.
_cwd_env = Path(os.getcwd()) / ".env"
if _cwd_env.exists():
    for _line in _cwd_env.read_text(encoding="utf-8").splitlines():
        if _line.strip() and not _line.lstrip().startswith("#") and "=" in _line:
            _key, _val = _line.split("=", 1)
            os.environ.setdefault(_key.strip(), _val.strip())
