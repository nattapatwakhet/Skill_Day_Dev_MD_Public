#!/usr/bin/env python3
"""Read-only local capability probe; prints presence/state without secret values."""

from pathlib import Path
import json
import shutil
import subprocess


def command(name: str) -> dict[str, object]:
    path = shutil.which(name)
    return {"available": bool(path), "path": path}


def docker_state() -> str:
    if not shutil.which("docker"):
        return "unavailable"
    try:
        result = subprocess.run(["docker", "info", "--format", "{{.ServerVersion}}"], capture_output=True, text=True, timeout=5)
    except (OSError, subprocess.SubprocessError):
        return "error"
    return "ready" if result.returncode == 0 else "not-ready"


def main() -> int:
    commands = ["git", "rg", "python3", "node", "npm", "pnpm", "php", "composer", "flutter", "dart", "docker", "mysql", "ffmpeg"]
    result = {"commands": {name: command(name) for name in commands}, "docker": docker_state(), "notes": ["Tool/plugin/connectors must be checked from the active session; this probe covers local executables only.", "Credential presence is intentionally not printed."]}
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
