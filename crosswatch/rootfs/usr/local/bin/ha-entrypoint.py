#!/usr/bin/env python3
"""Home Assistant startup wrapper for the upstream CrossWatch image.

The Supervisor writes the app options to /data/options.json. This script
translates them into the environment variables the upstream entrypoint
already understands, then execs that entrypoint unchanged:

    timezone   -> TZ            (empty: keep the Supervisor-provided TZ)
    cli_only   -> CW_CLI_ONLY
    allocator  -> CW_ALLOCATOR
    puid       -> APP_UID
    pgid       -> APP_GID

RUNTIME_DIR, WEB_HOST and WEB_PORT are pinned to the values the Home
Assistant port/folder mapping in config.yaml is built around.
"""

import json
import os
import sys

OPTIONS_PATH = "/data/options.json"
UPSTREAM_ENTRYPOINT = "/usr/local/bin/entrypoint.sh"

# CrossWatch has no use for the Supervisor API, so do not hand its token
# to a network-facing process.
TOKEN_VARIABLES = ("SUPERVISOR_TOKEN", "HASSIO_TOKEN")


def log(message):
    print(f"[ha-entrypoint] {message}", flush=True)


def fail(message):
    print(f"[ha-entrypoint] ERROR: {message}", file=sys.stderr, flush=True)
    sys.exit(1)


def load_options():
    try:
        with open(OPTIONS_PATH, encoding="utf-8") as handle:
            options = json.load(handle)
    except FileNotFoundError:
        # Running outside Home Assistant (for example a plain docker run
        # while debugging): fall back to the upstream defaults.
        log(f"{OPTIONS_PATH} not found; using upstream defaults")
        return {}
    except (OSError, ValueError) as error:
        fail(f"cannot read {OPTIONS_PATH}: {error}")
    if not isinstance(options, dict):
        fail(f"{OPTIONS_PATH} does not contain a JSON object")
    return options


def check_timezone(name):
    try:
        from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
    except ImportError:  # pragma: no cover - Python 3.9+ always has it
        return
    try:
        ZoneInfo(name)
    except (ZoneInfoNotFoundError, ValueError):
        fail(
            f"timezone option {name!r} is not a known IANA time zone "
            "(for example America/Los_Angeles); fix it on the app's "
            "Configuration tab, or leave it empty to use the Home "
            "Assistant system time zone"
        )


def check_id(options, key):
    value = options.get(key)
    if value is None:
        return None
    if isinstance(value, bool) or not isinstance(value, int):
        fail(f"{key} option must be a whole number, got {value!r}")
    if not 1 <= value <= 65535:
        fail(f"{key} option must be between 1 and 65535, got {value}")
    return value


def build_environment(options):
    env = dict(os.environ)

    for name in TOKEN_VARIABLES:
        env.pop(name, None)

    # Pinned to match config.yaml: app_config is mounted at /config and
    # container port 8787 is the exposed/web UI port.
    env["RUNTIME_DIR"] = "/config"
    env["WEB_HOST"] = "0.0.0.0"
    env["WEB_PORT"] = "8787"

    timezone = options.get("timezone")
    if timezone:
        if not isinstance(timezone, str):
            fail(f"timezone option must be text, got {timezone!r}")
        timezone = timezone.strip()
        if timezone:
            check_timezone(timezone)
            env["TZ"] = timezone

    cli_only = options.get("cli_only")
    if cli_only is not None:
        if not isinstance(cli_only, bool):
            fail(f"cli_only option must be true or false, got {cli_only!r}")
        env["CW_CLI_ONLY"] = "1" if cli_only else "0"

    allocator = options.get("allocator")
    if allocator is not None:
        if allocator not in ("jemalloc", "default"):
            fail(
                "allocator option must be 'jemalloc' or 'default', "
                f"got {allocator!r}"
            )
        env["CW_ALLOCATOR"] = allocator

    puid = check_id(options, "puid")
    if puid is not None:
        env["APP_UID"] = str(puid)
    pgid = check_id(options, "pgid")
    if pgid is not None:
        env["APP_GID"] = str(pgid)

    return env


def main():
    env = build_environment(load_options())
    log(
        "starting CrossWatch "
        f"(TZ={env.get('TZ', 'system default')}, "
        f"CW_CLI_ONLY={env.get('CW_CLI_ONLY', '0')}, "
        f"CW_ALLOCATOR={env.get('CW_ALLOCATOR', 'jemalloc')}, "
        f"uid:gid={env.get('APP_UID', '1000')}:{env.get('APP_GID', '1000')})"
    )
    try:
        os.execve(
            UPSTREAM_ENTRYPOINT,
            [UPSTREAM_ENTRYPOINT, *sys.argv[1:]],
            env,
        )
    except OSError as error:
        fail(f"cannot execute {UPSTREAM_ENTRYPOINT}: {error}")


if __name__ == "__main__":
    main()
