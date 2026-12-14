# Lovelace card

🇫🇷 [Version française](../fr/card.md)

The integration loads its card by itself: no Lovelace resource to add. After an update, reload the
page once (the card file has a new address at each version).

## Add the card

Dashboard → **Edit** → **Add card** → **Nextcloud News** (or a **Manual** card with the YAML below).

```yaml
type: custom:nextcloud-news-card
# entry: <config entry ID>   # default: the account of the logged-in person
title: News
show_folders: true
show_items: true
max_items: 10
only_unread: true
```

| Option | Default | Description |
|---|---|---|
| `entry` | the account of the logged-in person | Account shown. Without it, the card shows the account [linked to the person](configuration.md#link-an-account-to-a-person) who is logged in, or the only account. Set it to always show the same account (for example on a shared tablet). |
| `title` | Nextcloud News | Card title. |
| `show_folders` | true | Folders and feeds tree. |
| `show_items` | true | Latest articles. |
| `max_items` | 10 | Number of articles (1 to 100). |
| `only_unread` | true | Only unread articles. |

All options are in the visual editor.

## What it shows

- **Header**: total of unread articles (a tap opens Nextcloud News), starred articles, a red dot when
  feeds are in error, and **Mark all as read**.
- **Folders and feeds**: folders open with a tap. Each feed shows its favicon, its unread articles as a
  bar, and ⚠ when it is in error (the error shows on hover). A tap on a feed opens it in Nextcloud News.
  ✓ marks a feed or a folder as read.
- **Latest articles**: title (a tap opens the article), feed, relative date, ☆ to star, ✓ to mark as
  read.

Marking a feed, a folder or everything as read always asks for a confirmation in the card.

## When several people share Home Assistant

Link each account to its person in the [options](configuration.md#link-an-account-to-a-person). The
same dashboard then shows each person their own articles. When a person has no linked account and there
are several accounts, the card asks to choose one in its options.
