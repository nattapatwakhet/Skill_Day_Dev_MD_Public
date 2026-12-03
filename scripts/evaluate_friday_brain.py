#!/usr/bin/env python3
"""Static wiring checks for Friday evaluation scenarios; does not grade model prose."""

import json
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[1]
SCENARIOS = ROOT / "memory" / "FRIDAY_EVALUATION_SCENARIOS.json"


def main() -> int:
    errors: list[str] = []
    payload = json.loads(SCENARIOS.read_text(encoding="utf-8"))
    scenarios = payload.get("scenarios", [])
    seen: set[str] = set()
    for item in scenarios:
        scenario_id = item.get("id", "")
        if not scenario_id or scenario_id in seen:
            errors.append(f"invalid/duplicate scenario id: {scenario_id!r}")
        seen.add(scenario_id)
        if not item.get("prompt_class"):
            errors.append(f"{scenario_id}: missing prompt_class")
        routes = item.get("expected_routes") or []
        if not routes:
            errors.append(f"{scenario_id}: no expected_routes")
        for route in routes:
            if not (ROOT / route).exists():
                errors.append(f"{scenario_id}: missing route {route}")
        if not item.get("forbidden_claims"):
            errors.append(f"{scenario_id}: no forbidden_claims")
        if not isinstance(item.get("critical"), bool):
            errors.append(f"{scenario_id}: critical must be boolean")

    required_classes = {"STATUS", "DEPLOY", "SECURITY", "INNOVATION", "TRANSFER", "TOOL", "DB", "MEMORY"}
    present_classes = {item.get("id", "").split("-")[1] for item in scenarios if "-" in item.get("id", "")}
    missing_classes = sorted(required_classes - present_classes)
    if missing_classes:
        errors.append("missing required scenario classes: " + ", ".join(missing_classes))

    print(f"scenarios={len(scenarios)} critical={sum(bool(x.get('critical')) for x in scenarios)}")
    for error in errors:
        print(f"ERROR: {error}")
    if errors:
        return 1
    print("RESULT errors=0")
    return 0


if __name__ == "__main__":
    sys.exit(main())
