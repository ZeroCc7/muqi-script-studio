from __future__ import annotations

import os
import sys
from pathlib import Path
from typing import Mapping, MutableMapping


APP_NAME = "Muqi Script Studio"

CONFIG_KEYS = [
    "OPENAI_API_KEY",
    "OPENAI_BASE_URL",
    "OPENAI_MODEL_ID",
    "DASHSCOPE_API_KEY",
    "IMAGE_API_KEY",
    "IMAGE_BASE_URL",
    "DATABASE_URL",
    "ATTACHMENT_STORAGE",
    "UPLOAD_DIR",
    "UPLOAD_URL_PREFIX",
    "SUPABASE_URL",
    "SUPABASE_SECRET_KEY",
    "SUPABASE_BUCKET",
]

SECRET_KEYS = {
    "OPENAI_API_KEY",
    "DASHSCOPE_API_KEY",
    "IMAGE_API_KEY",
    "DATABASE_URL",
    "SUPABASE_SECRET_KEY",
}


def user_config_dir(
    platform_name: str | None = None,
    env: Mapping[str, str] | None = None,
) -> Path:
    platform_name = platform_name or sys.platform
    env = env or os.environ
    if platform_name.startswith("win"):
        base = env.get("APPDATA") or str(Path.home() / "AppData" / "Roaming")
        return Path(base) / APP_NAME
    if platform_name == "darwin":
        base = Path(env.get("HOME") or str(Path.home())) / "Library" / "Application Support"
        return base / APP_NAME
    base = Path(env.get("XDG_CONFIG_HOME") or str(Path.home() / ".config"))
    return base / "muqi-script-studio"


def user_env_path(
    platform_name: str | None = None,
    env: Mapping[str, str] | None = None,
) -> Path:
    return user_config_dir(platform_name=platform_name, env=env) / ".env"


def parse_env_text(text: str) -> dict[str, str]:
    values: dict[str, str] = {}
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        if key not in CONFIG_KEYS:
            continue
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in {"'", '"'}:
            value = value[1:-1]
        values[key] = value
    return values


def read_env_file(path: Path) -> dict[str, str]:
    if not path.exists():
        return {}
    return parse_env_text(path.read_text(encoding="utf-8"))


def write_user_env(values: Mapping[str, str], path: Path | None = None) -> Path:
    target = path or user_env_path()
    target.parent.mkdir(parents=True, exist_ok=True)
    lines = []
    for key in CONFIG_KEYS:
        if key in values and str(values[key]).strip():
            lines.append(f"{key}={str(values[key]).strip()}")
    target.write_text("\n".join(lines) + ("\n" if lines else ""), encoding="utf-8")
    return target


def load_app_env(
    project_env: Path | None = None,
    user_env: Path | None = None,
    env: MutableMapping[str, str] | None = None,
) -> None:
    target_env = env if env is not None else os.environ
    project_values = read_env_file(project_env or Path(".env"))
    user_values = read_env_file(user_env or user_env_path())
    for key, value in project_values.items():
        target_env.setdefault(key, value)
    for key, value in user_values.items():
        target_env[key] = value


def mask_secret(value: str) -> str:
    if not value:
        return ""
    if len(value) <= 8:
        return "*" * len(value)
    return f"{value[:4]}{'*' * max(6, len(value) - 8)}{value[-4:]}"


def config_payload() -> dict[str, object]:
    path = user_env_path()
    values = read_env_file(path)
    effective = {key: os.environ.get(key, "") for key in CONFIG_KEYS if os.environ.get(key, "")}
    return {
        "path": str(path),
        "exists": path.exists(),
        "values": values,
        "masked": {
            key: mask_secret(value) if key in SECRET_KEYS else value
            for key, value in values.items()
        },
        "effectiveMasked": {
            key: mask_secret(value) if key in SECRET_KEYS else value
            for key, value in effective.items()
        },
        "configured": bool(effective.get("OPENAI_API_KEY"))
        and effective.get("OPENAI_API_KEY") != "your_api_key_here",
        "keys": CONFIG_KEYS,
        "secretKeys": sorted(SECRET_KEYS),
    }
