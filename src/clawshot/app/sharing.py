"""Player share strings bind the existing canonical CS1 settings to one generator version."""

import re
from importlib.metadata import version

from clawshot.app.schema import settings_payload, validate


def share_settings(text: str, generator_version: str | None = None) -> str:
    return f"Clawshot-{generator_version or version('clawshot')}:{text}"


def player_settings(settings) -> dict:
    payload = settings_payload(settings)
    return payload | {"share_string": share_settings(payload["settings_string"])}


def unwrap_settings(text: str) -> str:
    """Remove just one matching wrapper, leaving the version and payload for their usual checks."""
    text = text.strip()
    if len(text) >= 6 and text.startswith("```") and text.endswith("```"):
        return re.sub(r"^[a-zA-Z][\w+-]*\s+(?=Clawshot-)", "", text[3:-3].strip(), count=1)
    if len(text) >= 2 and text[0] in "`'\"" and text[0] == text[-1]:
        return text[1:-1].strip()
    return text


def import_settings(text: str, *, spec=None, seed: int | None = None):
    if not isinstance(text, str):
        raise ValueError("Paste the whole settings string copied from Clawshot.")
    prefix, separator, canonical = unwrap_settings(text).partition(":")
    expected = "Clawshot-" + version("clawshot")
    if not separator or not prefix.startswith("Clawshot-"):
        raise ValueError("Paste the whole settings string copied from Clawshot, including its version.")
    if prefix != expected:
        raise ValueError(f"This string needs {prefix}. Open that version of Clawshot to make the same seed.")
    return validate(text=canonical, spec=spec, seed=seed)
