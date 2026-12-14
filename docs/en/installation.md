# Installation

🇫🇷 [Version française](../fr/installation.md)

## Requirements

- Home Assistant 2026.10 or later.
- A Nextcloud server with the **News** app enabled for your user. API v1-3 is required (News 15 or later).
- A Nextcloud **app password** (see below).

## With HACS (recommended)

1. Open HACS, menu **⋮ → Custom repositories**.
2. Add `https://github.com/lunarok/ha-nextcloud-news`, category **Integration**.
3. Search for **Nextcloud News**, install it, then restart Home Assistant.

## Manual installation

1. Download `nextcloud_news.zip` from the [latest release](https://github.com/lunarok/ha-nextcloud-news/releases/latest).
2. Unzip it into `config/custom_components/nextcloud_news/`.
3. Restart Home Assistant.

## Create an app password

1. In Nextcloud, open **Personal settings → Security**.
2. Under **Devices & sessions**, enter a name such as "Home Assistant" and select **Create new app password**.
3. Copy the password: it is shown only once.

An app password can be revoked at any time without changing your account password.

Next step: [Configuration](configuration.md).
