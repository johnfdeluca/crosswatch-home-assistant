#!/usr/bin/env python3
"""Validate the Home Assistant app packaging in this repository.

Run locally or in CI:
    pip install pyyaml
    python3 tools/validate.py

Checks the things that otherwise only fail when the Supervisor tries to
load the app: required config keys, option/schema/translation agreement,
port agreement, and that the pinned CrossWatch version is mentioned in
the changelog and README.
"""

import re
import sys
from pathlib import Path

try:
    import yaml
except ImportError:
    sys.exit("PyYAML is required: pip install pyyaml")

ROOT = Path(__file__).resolve().parent.parent
APP = ROOT / "crosswatch"

errors = []


def check(condition, message):
    if not condition:
        errors.append(message)


def load_yaml(path):
    try:
        return yaml.safe_load(path.read_text(encoding="utf-8"))
    except Exception as error:  # noqa: BLE001 - report and continue
        errors.append(f"{path.relative_to(ROOT)}: cannot parse YAML: {error}")
        return {}


repository = load_yaml(ROOT / "repository.yaml")
check(bool(repository.get("name")), "repository.yaml: name is required")

config = load_yaml(APP / "config.yaml")
for key in ("name", "version", "slug", "description", "arch"):
    check(bool(config.get(key)), f"crosswatch/config.yaml: {key} is required")
check(
    isinstance(config.get("version"), str),
    "crosswatch/config.yaml: version must be a quoted string",
)
check(
    set(config.get("arch") or []) <= {"aarch64", "amd64"},
    "crosswatch/config.yaml: arch must only contain aarch64/amd64 "
    "(the architectures the upstream image publishes)",
)
check(
    bool(re.fullmatch(r"[A-Za-z0-9_.-]+", str(config.get("slug", "")))),
    "crosswatch/config.yaml: slug contains invalid characters",
)

options = config.get("options") or {}
schema = config.get("schema") or {}
check(
    set(options) == set(schema),
    "crosswatch/config.yaml: options and schema keys differ: "
    f"{sorted(set(options) ^ set(schema))}",
)

translations = load_yaml(APP / "translations" / "en.yaml")
check(
    set((translations.get("configuration") or {})) == set(schema),
    "crosswatch/translations/en.yaml: configuration keys must match schema",
)
check(
    set((translations.get("network") or {})) == set(config.get("ports") or {}),
    "crosswatch/translations/en.yaml: network keys must match ports",
)

dockerfile = (APP / "Dockerfile").read_text(encoding="utf-8")
match = re.search(r"^ARG CROSSWATCH_VERSION=(\S+)$", dockerfile, flags=re.M)
check(match is not None, "crosswatch/Dockerfile: ARG CROSSWATCH_VERSION not found")
if match:
    pinned = match.group(1)
    check(
        bool(re.fullmatch(r"\d+\.\d+\.\d+", pinned)),
        f"crosswatch/Dockerfile: pinned version {pinned!r} is not x.y.z",
    )
    for name in ("CHANGELOG.md", "README.md"):
        text = (APP / name).read_text(encoding="utf-8")
        check(
            pinned in text,
            f"crosswatch/{name}: does not mention pinned CrossWatch {pinned}",
        )

for path in (
    APP / "rootfs/usr/local/bin/ha-entrypoint.py",
    ROOT / "tools/update_crosswatch.py",
    ROOT / "tools/validate.py",
):
    try:
        compile(path.read_text(encoding="utf-8"), str(path), "exec")
    except SyntaxError as error:
        errors.append(f"{path.relative_to(ROOT)}: syntax error: {error}")

if errors:
    print("Validation failed:")
    for error in errors:
        print(f"  - {error}")
    sys.exit(1)

print(
    f"OK: {config.get('name')} app {config.get('version')} "
    f"(CrossWatch {match.group(1) if match else '?'})"
)
