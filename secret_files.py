"""Secrets from files: every secret variable NAME can also come as NAME_FILE, a path to a file that
holds the value (Docker/Kubernetes secrets, e.g. /run/secrets/secret_key).

- NAME, when set and not empty, wins, so plain environment variables keep working.
- Otherwise the file is read and one trailing newline (\\n or \\r\\n) removed; an empty file counts
  as unset.
- A NAME_FILE whose file cannot be read raises SecretFileError: a server must stop loudly instead of
  falling back to a built-in default. check_secret_files() does that for a list of names at start.
- Only that one file is read, never its directory.

Identical copy in every Ophir app (like ophir_auth.py); change them together.
"""
import os
from pathlib import Path


class SecretFileError(RuntimeError):
    """NAME_FILE points at a file that cannot be read."""


def _strip_newline(text):
    if text.endswith("\r\n"):
        return text[:-2]
    if text.endswith("\n"):
        return text[:-1]
    return text


def secret(name, default=""):
    """The value of NAME, else the content of the file NAME_FILE names, else default."""
    value = os.environ.get(name, "")
    if value.strip():
        return value
    path = os.environ.get(name + "_FILE", "").strip()
    if not path:
        return default
    try:
        content = _strip_newline(Path(path).read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError) as error:
        raise SecretFileError(f"{name}_FILE={path} ist nicht lesbar: {error}") from error
    return content if content.strip() else default


def check_secret_files(names):
    """Reads every NAME_FILE among names once, so a missing or unreadable file stops the start."""
    for name in names:
        secret(name)
