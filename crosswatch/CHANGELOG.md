# Changelog

## 0.1.2

- Update CrossWatch to 0.17.5 (`ghcr.io/cenodude/crosswatch:0.17.5`).

## 0.1.1

- Update CrossWatch to 0.17.4 (`ghcr.io/cenodude/crosswatch:0.17.4`).

## 0.1.0

- Initial Home Assistant app packaging of CrossWatch 0.17.3
  (`ghcr.io/cenodude/crosswatch:0.17.3`, amd64 and aarch64).
- Web UI, API, webhooks and auth callbacks on port 8787, with an
  **Open Web UI** button and a TCP watchdog.
- All CrossWatch data in the per-app configuration folder (`/config`),
  included in Home Assistant backups; backups are cold so the SQLite
  databases are copied consistently.
- Configuration options for time zone override, API/CLI-only mode,
  memory allocator, and the user/group ID CrossWatch runs as.
