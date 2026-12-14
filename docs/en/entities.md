# Entities

🇫🇷 [Version française](../fr/entities.md)

Entity IDs below assume the default device name `Nextcloud News (alice)`.

## Sensors

| Entity | State | Attributes |
|---|---|---|
| Unread articles `sensor.nextcloud_news_alice_unread_articles` | Total of unread articles (`measurement`, long-term statistics). | |
| Busiest feeds `sensor.nextcloud_news_alice_busiest_feeds` | Title of the feed with the most unread articles, unknown when everything is read. | `feeds`: every feed with unread articles, most unread first: `title`, `unread`, `url`, `favicon`, `folder`. `summary`: the first feeds (option) as `Title (n) · Title (n)`, empty when everything is read. Neither is recorded in the history. |
| Latest article `sensor.nextcloud_news_alice_latest_article` | Title of the newest unread article. | `id`, `feed`, `url`, `author`, `published`. |
| Starred articles | Number of starred articles. | |
| Feeds (diagnostic) | Number of feeds. | |
| News version (diagnostic, disabled by default) | Version of the News app. | |

Feed titles that a site repeats twice ("SiteSite") are shown once. To change a title for good, use
[rename_feed](actions.md#rename-a-feed).

## Folder sensors

With the *Folder sensors* option, each News folder gets an unread articles sensor, for example
`sensor.nextcloud_news_alice_tech_unread` for a folder named "Tech": its state is the unread articles
of the folder's feeds (`measurement`), its attributes are `folder_id` and `feeds` (`title`, `unread`,
not recorded). Sensors of new folders appear at the next update, those of deleted folders are
removed. Feeds outside any folder are only counted in *Unread articles*.

## Binary sensors

| Entity | On when | Attributes |
|---|---|---|
| Above threshold | Unread articles exceed the threshold (option). | `threshold` |
| Feeds in error (`problem`) | At least one feed failed its last updates. | `feeds`: `title`, `errors`, `last_error`, `url`. |
| News health (`problem`, diagnostic) | News reports a warning: cron not configured, wrong database charset. | `cron_misconfigured`, `db_charset_incorrect` |

## Events

| Event | When | Data |
|---|---|---|
| `nextcloud_news_new_items` | An update finds unread articles newer than the previous update (among the 20 newest). | `config_entry_id`, `count`, `feeds` (titles), `items` (same fields as [get_items](actions.md#get-articles)). |
| `nextcloud_news_feed_error` | A feed goes from 0 to 1 or more update errors. | `config_entry_id`, `feed_id`, `title`, `url`, `errors`, `last_error`. |
| `nextcloud_news_keyword_found` | A new unread article has a [keyword](configuration.md#keywords) in its title (one event per article). | `config_entry_id`, `keyword`, `item` (same fields as [get_items](actions.md#get-articles)). |

No event is fired on the first update after a start.

```yaml
automation:
  - alias: "Notify new articles"
    triggers:
      - trigger: event
        event_type: nextcloud_news_new_items
    actions:
      - action: notify.notify
        data:
          title: "{{ trigger.event.data.count }} new articles"
          message: "{{ trigger.event.data.feeds | join(', ') }}"
```
