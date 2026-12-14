<img src="custom_components/nextcloud_news/brand/logo@2x.png" alt="Nextcloud News for Home Assistant" height="96">

# Nextcloud News for Home Assistant

🇫🇷 [Version française](README.fr.md)

A Home Assistant custom integration (HACS) for the [Nextcloud News](https://apps.nextcloud.com/apps/news)
app (RSS reader): unread articles, busiest feeds, feeds in error, latest article, events for new
articles and watched keywords, repairs for failing feeds, actions to mark articles as read, star them
or read them in a script, and a Lovelace card.

> This project is not affiliated with or endorsed by Nextcloud GmbH.

## Features

- **Sensors**: unread articles (long-term statistics), busiest feeds (full list and a
  `Title (n) · Title (n)` summary), latest article, starred articles, unread per folder (option).
- **Binary sensors**: above an unread threshold, feeds in error (with the last error), News health.
- **Actions**: `mark_read` (feed, folder, articles or everything), `star` / `unstar`, `get_items`
  (response with titles, feeds, links, dates), `rename_feed`, `refresh`.
- **Events**: `nextcloud_news_new_items`, `nextcloud_news_feed_error`,
  `nextcloud_news_keyword_found`.
- **Keywords** watched in the titles of new articles, with an optional notification.
- **Repairs** for feeds that keep failing.
- **Lovelace card**, loaded automatically: unread total, folders and feeds tree, latest articles, mark
  as read and star.
- **One account per person**: link each account to a Home Assistant person; the card and the actions
  then use the account of the person who is logged in.
- Config flow with connection check, reauthentication, reconfiguration, options, diagnostics.
- English and French.

## Installation (HACS)

1. In HACS, add this repository as a custom repository (category *Integration*).
2. Install **Nextcloud News** and restart Home Assistant.
3. Go to **Settings → Devices & services → Add integration → Nextcloud News**.

You need a Nextcloud **app password** (Personal settings → Security), not your account password.

## Documentation

[Full documentation](docs/en/README.md): [installation](docs/en/installation.md),
[configuration](docs/en/configuration.md), [entities and events](docs/en/entities.md),
[actions with examples](docs/en/actions.md), [Lovelace card](docs/en/card.md), [troubleshooting](docs/en/troubleshooting.md),
[FAQ](docs/en/faq.md) (including how to replace REST sensors).

## Contributing

See [CLAUDE.md](CLAUDE.md) for the repository rules: every pull request bumps the version in
`manifest.json` and fills the English and French release notes of the pull request template, unless it
has the `no-release` label. Every merged pull request is released automatically.

## License

[GPL-3.0](LICENSE)
