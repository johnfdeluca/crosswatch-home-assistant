#!/usr/bin/env python3
"""Bump the pinned CrossWatch version in this app repository.

Usage:
    python3 tools/update_crosswatch.py 0.18.0
    python3 tools/update_crosswatch.py 0.18.0 --app-version 0.2.0

This updates:
  * ARG CROSSWATCH_VERSION in crosswatch/Dockerfile
  * version in crosswatch/config.yaml (patch-bumped unless --app-version
    is given), which is what makes Home Assistant offer the update
  * a new entry at the top of crosswatch/CHANGELOG.md
  * the pinned-version mentions in crosswatch/README.md and README.md
    (tools/validate.py requires the README to name the pinned version)

It deliberately does not check that the upstream image tag exists:
verify `ghcr.io/cenodude/crosswatch:<version>` is published, and read
the upstream release notes, before committing.
"""

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCKERFILE = ROOT / "crosswatch" / "Dockerfile"
CONFIG = ROOT / "crosswatch" / "config.yaml"
CHANGELOG = ROOT / "crosswatch" / "CHANGELOG.md"
APP_README = ROOT / "crosswatch" / "README.md"
ROOT_README = ROOT / "README.md"

VERSION_RE = re.compile(r"^\d+\.\d+\.\d+$")


def replace_once(path, pattern, replacement, description):
    text = path.read_text(encoding="utf-8")
    new_text, count = re.subn(pattern, replacement, text, count=1, flags=re.M)
    if count != 1:
        sys.exit(f"error: could not find {description} in {path}")
    path.write_text(new_text, encoding="utf-8")
    return text


def current_app_version():
    match = re.search(
        r'^version:\s*"?(\d+)\.(\d+)\.(\d+)"?\s*$',
        CONFIG.read_text(encoding="utf-8"),
        flags=re.M,
    )
    if not match:
        sys.exit(f"error: could not read version from {CONFIG}")
    return tuple(int(part) for part in match.groups())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "crosswatch_version",
        help="upstream CrossWatch version to pin, without the leading v",
    )
    parser.add_argument(
        "--app-version",
        help="app version to set (default: bump the current patch version)",
    )
    args = parser.parse_args()

    upstream = args.crosswatch_version.lstrip("v")
    if not VERSION_RE.match(upstream):
        sys.exit(f"error: {args.crosswatch_version!r} is not a version like 0.18.0")

    if args.app_version:
        if not VERSION_RE.match(args.app_version):
            sys.exit(f"error: {args.app_version!r} is not a version like 0.2.0")
        app_version = args.app_version
    else:
        major, minor, patch = current_app_version()
        app_version = f"{major}.{minor}.{patch + 1}"

    old = re.search(
        r"^ARG CROSSWATCH_VERSION=(\S+)\s*$",
        DOCKERFILE.read_text(encoding="utf-8"),
        flags=re.M,
    )
    if not old:
        sys.exit(f"error: could not read pinned version from {DOCKERFILE}")
    old_upstream = old.group(1)

    replace_once(
        DOCKERFILE,
        r"^ARG CROSSWATCH_VERSION=.*$",
        f"ARG CROSSWATCH_VERSION={upstream}",
        "ARG CROSSWATCH_VERSION",
    )
    replace_once(
        CONFIG,
        r'^version:.*$',
        f'version: "{app_version}"',
        "version",
    )

    replace_once(
        APP_README,
        rf"ghcr\.io/cenodude/crosswatch:{re.escape(old_upstream)}",
        f"ghcr.io/cenodude/crosswatch:{upstream}",
        "pinned image mention",
    )
    replace_once(
        ROOT_README,
        rf"ghcr\.io/cenodude/crosswatch:{re.escape(old_upstream)}` in app version \d+\.\d+\.\d+",
        f"ghcr.io/cenodude/crosswatch:{upstream}` in app version {app_version}",
        "pinned image mention",
    )

    changelog = CHANGELOG.read_text(encoding="utf-8")
    entry = (
        f"## {app_version}\n\n"
        f"- Update CrossWatch to {upstream} "
        f"(`ghcr.io/cenodude/crosswatch:{upstream}`).\n\n"
    )
    marker = "# Changelog\n\n"
    if marker not in changelog:
        sys.exit(f"error: could not find changelog heading in {CHANGELOG}")
    CHANGELOG.write_text(
        changelog.replace(marker, marker + entry, 1), encoding="utf-8"
    )

    print(f"CrossWatch pinned to {upstream}; app version is now {app_version}.")
    print("Next: verify the upstream image tag exists, review the upstream")
    print("release notes, then commit and push (or copy crosswatch/ into")
    print("local_apps and choose Rebuild on the app page).")


if __name__ == "__main__":
    main()
