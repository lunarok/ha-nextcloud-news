# Troubleshooting

🇫🇷 [Version française](../fr/troubleshooting.md)

## Cannot connect

- Open `https://<your server>/index.php/apps/news/api` in a browser: it must answer a JSON list of API levels that contains `v1-3`, for example `{"apiLevels":["v1-2","v1-3","v2"]}`.
- Self-signed certificate: turn off **Verify the SSL certificate** (Reconfigure).
- Behind a **reverse proxy** (Traefik, nginx, Caddy…): the `Authorization` header must reach Nextcloud. If the proxy adds its own authentication (basic auth, forward auth, SSO), exclude `/index.php/apps/news/api/` from it, or the proxy answers instead of Nextcloud.
- An HTML page instead of JSON (login page, error page) is reported as "cannot connect".

## Credentials refused

- Use an **app password**, not your account password (mandatory with two-factor authentication).
- Check the login name: it can differ from the display name.

## Feeds in error

The *Feeds in error* binary sensor lists failing feeds with the last error. Fix the feed in Nextcloud News (address, site down). The error count goes back to 0 after a successful update of the feed. A feed that fails at least *Feed error threshold* times (option, 10 by default) also shows up in **Settings → Repairs**.

## News health

*Cron misconfigured* means feeds are not updated in the background: configure the Nextcloud background jobs in **cron** mode.

## Diagnostics

**Settings → Devices & services → Nextcloud News → ⋮ → Download diagnostics**. Address, username, password, linked person, keywords and feed titles are removed.

## Debug logs

```yaml
logger:
  logs:
    custom_components.nextcloud_news: debug
```
