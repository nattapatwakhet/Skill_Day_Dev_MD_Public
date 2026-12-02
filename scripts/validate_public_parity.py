#!/usr/bin/env python3
"""Validate public top-level skill capability parity against a sibling private checkout."""

from pathlib import Path
import sys

PUBLIC = Path(__file__).resolve().parents[1]
PRIVATE = PUBLIC.parent / "day_dev"
MAPPED = {
    "personal_engineering_style_skill.md": "engineering_work_style_skill.md",
    "personal_design_style_skill.md": "frontend_design_skill.md",
    "personal_web_build_style_skill.md": "engineering_work_style_skill.md",
}


def skill_names(root: Path) -> set[str]:
    return {path.name for path in root.glob("*_skill.md") if path.is_file()}


def main() -> int:
    public = skill_names(PUBLIC)
    if not PRIVATE.is_dir():
        print("SKIP sibling private checkout unavailable; self-contained public validation only")
        return 0
    private = skill_names(PRIVATE)
    unresolved = sorted(name for name in private if name not in public and MAPPED.get(name) not in public)
    stale_map = sorted(name for name, target in MAPPED.items() if name not in private or target not in public)
    if unresolved or stale_map:
        for name in unresolved:
            print(f"FAIL missing public capability: {name}")
        for name in stale_map:
            print(f"FAIL stale parity mapping: {name} -> {MAPPED[name]}")
        return 1
    direct = len(private - set(MAPPED))
    print(f"PASS top-level behavioral parity private={len(private)} direct={direct} mapped={len(MAPPED)} unresolved=0")
    return 0


if __name__ == "__main__":
    sys.exit(main())
