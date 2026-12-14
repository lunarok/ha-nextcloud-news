# Nextcloud News for Home Assistant

🇫🇷 [Version française](README.fr.md)

A Home Assistant custom integration (HACS) for the [Nextcloud News](https://apps.nextcloud.com/apps/news)
app: unread articles, feeds and folders, feeds in error, latest articles, and actions to mark articles
as read. It comes with its own Lovelace card.

> **Status: in development.** Available now: unread articles, busiest feeds, starred articles, feeds in
> error, unread threshold, News health, latest article, actions and events. The Lovelace card and the
> documentation come next.

> This project is not affiliated with or endorsed by Nextcloud GmbH.

## Installation (HACS)

1. In HACS, add this repository as a custom repository (category *Integration*).
2. Install **Nextcloud News** and restart Home Assistant.
3. Go to **Settings → Devices & services → Add integration → Nextcloud News**.

You need a Nextcloud **app password** (Personal settings → Security), not your account password.

## Contributing

See [CLAUDE.md](CLAUDE.md) for the repository rules: every pull request bumps the version in
`manifest.json` and fills the English and French release notes of the pull request template, unless it
has the `no-release` label. Every merged pull request is released automatically.

## License

[GPL-3.0](LICENSE)
