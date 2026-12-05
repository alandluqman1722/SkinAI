from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent


def load_backend_environment(project_root: Path = PROJECT_ROOT) -> Path:
    env_file = project_root / ".env"
    load_dotenv(env_file, override=False)
    return env_file


def environment_variable_status(name: str) -> str:
    value = os.getenv(name)
    if value is None:
        return "missing"
    return "present" if value.strip() else "empty"
