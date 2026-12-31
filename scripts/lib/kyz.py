"""Local kyz daemon helpers. Never read upstream API keys."""

import os
from pathlib import Path


def kyz_proxy_token() -> str | None:
    state_dirs: list[Path] = []
    local_appdata = os.environ.get("LOCALAPPDATA")
    if local_appdata:
        state_dirs.append(Path(local_appdata) / "kyz" / "daemon")
    state_home = os.environ.get("XDG_STATE_HOME") or str(Path.home() / ".local" / "state")
    state_dirs.append(Path(state_home) / "kyz" / "daemon")
    for directory in state_dirs:
        try:
            token = (directory / "proxy.token").read_text(encoding="utf-8").strip()
        except OSError:
            continue
        if token:
            return token
    return None
