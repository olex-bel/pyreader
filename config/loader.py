import tomllib
from typing import Any
from pathlib import Path
from copy import deepcopy

SUPPORTED_LLM_PROVIDERS = {'ollama'}
DEFAULT_CONFIG: dict[str, Any] = {
    "translator": {
        "provider": "",
        "model": "",
        "temperature": 0.7,
        "languages_data_path": ""
    },
}

def merge_configs(default: dict[str, Any], user: dict[str, Any]) -> dict[str, Any]:
    result = deepcopy(default)

    for key, value in user.items():
        if (
            key in result
            and isinstance(result[key], dict)
            and isinstance(value, dict)
        ):
            result[key] = merge_configs(result[key], value) # type: ignore
        else:
            result[key] = value

    return result

def validate_config(cfg: dict[str, Any]) -> None:
    translator = cfg["translator"]

    if not isinstance(translator["temperature"], (int, float)):
        raise TypeError("translator.temperature must be a number")

    if translator["provider"] not in SUPPORTED_LLM_PROVIDERS:
        raise ValueError(f"translator.provider must be one of {SUPPORTED_LLM_PROVIDERS}")

    if not (0.0 <= translator["temperature"] <= 2.0):
        raise ValueError("translator.temperature must be between 0.0 and 2.0")


def load_config(path: str | Path) -> dict[str, Any]:
    path = Path(path)

    if not path.exists():
        raise FileNotFoundError(f'Config file not found: {path}')

    with open(path, 'rb') as f:
        config = tomllib.load(f)
        config = merge_configs(DEFAULT_CONFIG, config)
        validate_config(config)
        return config
    