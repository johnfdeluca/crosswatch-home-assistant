# CrossWatch

CrossWatch tracks what you watch and syncs watchlists, ratings, history,
playback progress and collections across supported media servers and
trackers. This app packages the official CrossWatch Docker image
(`ghcr.io/cenodude/crosswatch`, pinned in the `Dockerfile`) for Home
Assistant; it does not modify CrossWatch itself.

Upstream documentation: <https://wiki.crosswatch.app/>
Upstream source and issues: <https://github.com/cenodude/CrossWatch>

Requires Supervisor 2026.07.1 or newer (the `app_config` folder type).
On an older Supervisor the app will not load; change
`type: "app_config"` to `type: "addon_config"` in `config.yaml` — same
folder, old name — or update Home Assistant first.

## First start

1. Start the app and select **Open Web UI** (by default
   `http://<your-home-assistant>:8787/`).
2. Create the CrossWatch administrator account when prompted. Do this
   promptly: until that account exists, the first visitor can claim it.
3. Connect your media servers / trackers, create a sync pair, and run it.
   The upstream
   [first-time setup guide](https://wiki.crosswatch.app/) walks through
   this in detail.

## Configuration

Options are on the app's **Configuration** tab and apply on restart.

| Option | Default | What it does |
| --- | --- | --- |
| Time zone override | *(empty)* | Empty uses the Home Assistant system time zone, which the Supervisor passes to the container. Set an IANA name such as `America/Los_Angeles` only if CrossWatch schedules should use a different zone. |
| API / CLI only mode | `false` | Sets `CW_CLI_ONLY=1`: no web UI, but the API, CLI, webhooks and auth callbacks keep working. |
| Memory allocator | `jemalloc` | Upstream default; returns memory after a sync. `default` switches to the Python allocator (`CW_ALLOCATOR=default`) if jemalloc misbehaves on your system. |
| User ID (PUID) / Group ID (PGID) | `1000` / `1000` | The IDs CrossWatch runs as and owns its files with (`APP_UID` / `APP_GID`). Change only if you need the files in the app configuration folder owned by a specific user. |

The host port can be changed under **Network** on the Configuration tab
if 8787 is already in use on your Home Assistant host. The container
port stays 8787; update any webhook URLs in Plex/Jellyfin/Emby and any
OAuth callback URLs to match the new host port.

## Where your data lives

CrossWatch stores everything — configuration, provider tokens, tracker
databases, mappings — in `/config` inside the container. This app maps
Home Assistant's per-app configuration folder there, so on the host the
files are in `app_configs/<app-id>/` (for a local install,
`app_configs/local_crosswatch/`), reachable through the Samba or a file
editor app. That folder is part of Home Assistant backups of this app.

Treat that folder as secret: it contains the tokens for every account
you connect. Do not share it, and protect your Home Assistant backups.

Backups of this app are *cold*: Home Assistant stops CrossWatch while
backing it up, so its SQLite databases are copied consistently. Expect a
short interruption of the web UI and Watcher during a backup. You can
also use CrossWatch's own **Backup & Restore** in its UI.

### Migrating from an existing Docker install

Either use CrossWatch's **Backup & Restore** export/import, or copy the
contents of your old `crosswatch_config` volume into
`app_configs/<app-id>/` while the app is stopped, then start it. The
upstream entrypoint fixes file ownership on startup. Keep the old
volume until you have verified the migrated install syncs correctly.

## Networking and security — please read

This app deliberately exposes CrossWatch on a real host port (8787)
instead of using Home Assistant ingress:

- Media-server **webhooks** and provider **OAuth callbacks** need to
  reach CrossWatch directly; they cannot go through ingress, which
  requires a Home Assistant login.
- CrossWatch has its own administrator account and multi-user profiles,
  which are independent of Home Assistant users.

Consequences:

- Anyone on your LAN can reach the CrossWatch login page. Create the
  administrator account immediately, use a strong password, and enable
  two-factor authentication in CrossWatch if you use it.
- **Do not port-forward 8787 from the internet.** If you need remote
  access, use a VPN, or put CrossWatch behind a reverse proxy with TLS
  and authentication, following the upstream wiki.
- The app asks for no Home Assistant or Supervisor API access, no host
  network, no devices and no extra privileges. The startup wrapper also
  removes the Supervisor token from the environment before starting
  CrossWatch, since CrossWatch has no use for it.

There is no sidebar panel in this version, because the upstream web UI
is not verified to work under the changing ingress path. **Open Web UI**
on the app page opens it directly.

## Updating

The CrossWatch version is pinned in the app's `Dockerfile`
(`CROSSWATCH_VERSION`). An update is a new app version that bumps that
pin; your data in the app configuration folder is untouched. Read the
upstream release notes before updating — CrossWatch releases frequently
and occasionally changes webhook URLs or adapter behaviour.

## Troubleshooting

- **App will not start, log mentions the time zone:** the override is
  not a valid IANA name. Clear it to use the Home Assistant time zone.
- **Port already in use:** change the host port under **Network**, then
  update webhook/callback URLs to match.
- **Web UI unreachable but the log looks healthy:** check you are using
  the host port shown on the Configuration tab, and that API/CLI only
  mode is off.
- **Files in `app_configs/<app-id>/` owned by user 1000:** that is the
  default PUID/PGID. The upstream entrypoint re-owns `/config` on every
  start, which can take a moment with a large tracker database.
- **Sync or provider problems:** those are CrossWatch itself, not the
  packaging. Check the app **Log** tab, then the
  [upstream wiki](https://wiki.crosswatch.app/) and
  [issues](https://github.com/cenodude/CrossWatch/issues).

## License

CrossWatch is licensed under AGPL-3.0. This packaging is unofficial and
not affiliated with or endorsed by the CrossWatch project.
