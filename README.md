# CrossWatch for Home Assistant

A Home Assistant app (formerly "add-on") packaging of
[CrossWatch](https://github.com/cenodude/CrossWatch): sync watchlists,
ratings, history, playback progress and collections across Plex,
Jellyfin, Emby, Trakt, SIMKL, AniList, MyAnimeList, TMDb, MDBList and
other media servers and trackers, with Watcher playback reporting that
needs no Plex Pass or Emby Premiere.

This is a thin wrapper, not a fork. The app's `Dockerfile` starts from
the official upstream image, pinned to a specific version
(`ghcr.io/cenodude/crosswatch:0.17.4` in app version 0.1.1), and adds
one small startup script that translates Home Assistant app options into
the environment variables the upstream entrypoint already understands.
Everything else — the web UI, API, webhooks, scheduler and databases —
is upstream CrossWatch, unchanged.

| Upstream Docker | This app |
| --- | --- |
| `ghcr.io/cenodude/crosswatch:latest` | Same image, version pinned in `crosswatch/Dockerfile` |
| Port `8787:8787` | Host port 8787 by default, changeable under **Network** |
| Volume `/config` | Per-app configuration folder (`app_configs/<app-id>/`) mounted at `/config`, included in backups |
| `TZ=...` | Home Assistant system time zone, with an optional override |
| `CW_CLI_ONLY`, `CW_ALLOCATOR` | Configuration options |
| `restart: unless-stopped` | **Start on boot** plus an optional watchdog |

Requires Home Assistant OS (or another Supervisor installation) on
`amd64` or `aarch64` — the architectures the upstream image publishes —
with Supervisor 2026.07.1 or newer. On an older Supervisor, change
`type: "app_config"` to `type: "addon_config"` in
`crosswatch/config.yaml` first; it is the same folder under its old name.

## Install

[![Open your Home Assistant instance and show the add app repository dialog with a specific repository URL pre-filled.](https://my.home-assistant.io/badges/supervisor_add_addon_repository.svg)](https://my.home-assistant.io/redirect/supervisor_add_addon_repository/?repository_url=https%3A%2F%2Fgithub.com%2Fjohnfdeluca%2Fcrosswatch-home-assistant)

Or add the repository manually: in **Settings → Apps → Install app →
⋮ → Repositories**, add
`https://github.com/johnfdeluca/crosswatch-home-assistant`, then install
**CrossWatch** from the app store under "CrossWatch for Home Assistant".
Without a published pre-built image the device builds the app on
install/update, which for this wrapper is just pulling the upstream
image plus copying one script. Start it, select **Open Web UI**, and
create the CrossWatch administrator account straight away.

## Install as a local app (alternative)

1. Install the **Samba share** or **Terminal & SSH** app if you do not
   already have a way to reach Home Assistant's folders.
2. Copy the `crosswatch` folder from this repository into the
   `local_apps` folder (older Samba shares call it `addons`), so you
   have `local_apps/crosswatch/config.yaml`.
3. In Home Assistant, go to **Settings → Apps → Install app**, open the
   top-right menu and select **Check for updates**.
4. **CrossWatch** appears under **Local apps**. Select it and choose
   **Install**. The Supervisor builds the image on your device, which
   pulls the pinned upstream image.
5. Start it, select **Open Web UI**, and create the CrossWatch
   administrator account straight away.

## Updating CrossWatch

CrossWatch releases often. To move to a new upstream version:

```sh
python3 tools/update_crosswatch.py 0.18.0   # example version
```

That bumps the pinned image in `crosswatch/Dockerfile`, bumps the app
version in `crosswatch/config.yaml`, and adds a changelog entry. First
check the new tag exists (`ghcr.io/cenodude/crosswatch:<version>`) and
read the upstream release notes; then commit/push, or copy the updated
`crosswatch` folder into `local_apps` and choose **Rebuild** on the app
page.

## Notes and limitations

- **No ingress / sidebar panel.** The UI is served on its own port
  because media-server webhooks and OAuth callbacks must reach
  CrossWatch without a Home Assistant login, and the upstream UI is not
  verified under the changing ingress path. Use **Open Web UI**.
- **Do not expose port 8787 to the internet.** Anyone who can reach it
  sees the CrossWatch login; create the admin account immediately and
  use a VPN or an authenticating TLS reverse proxy for remote access.
- **Data and secrets** live in `app_configs/<app-id>/`, including
  provider tokens. It is included in Home Assistant backups; backups
  are cold (the app is stopped) so the SQLite databases copy
  consistently.
- The app requests no Home Assistant/Supervisor API access, host
  network, devices or extra privileges.

Full details are in [`crosswatch/DOCS.md`](crosswatch/DOCS.md), which is
also the app's Documentation tab.

## License

The Home Assistant packaging in this repository is MIT-licensed (see
[`LICENSE`](LICENSE)). CrossWatch itself is AGPL-3.0, © its authors.
This packaging is unofficial and not affiliated with or endorsed by the
CrossWatch project.
