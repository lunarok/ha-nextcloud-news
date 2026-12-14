# Actions

🇫🇷 [Version française](../fr/actions.md)

`config_entry_id` (the account) is optional on every action when there is only one account.
Feeds and folders are given by ID or by exact title (case does not matter).

## Mark as read

`nextcloud_news.mark_read`: give exactly one of `feed`, `folder`, `item_ids` or `all`.

```yaml
action: nextcloud_news.mark_read
data:
  feed: "Example News"
```

```yaml
action: nextcloud_news.mark_read
data:
  item_ids: [1201, 1202]
```

```yaml
action: nextcloud_news.mark_read
data:
  all: true
```

Marking a feed, a folder or everything as read covers the articles known at the last update.

## Star and unstar

```yaml
action: nextcloud_news.star
data:
  item_ids: [1201]
```

`nextcloud_news.unstar` takes the same fields.

## Get articles

`nextcloud_news.get_items` returns articles, newest first. Use it with `response_variable`.

| Field | Default | Description |
|---|---|---|
| `type` | `unread` | `unread`, `starred`, `all`, `feed` or `folder`. |
| `feed` / `folder` | | For `feed` and `folder`. |
| `limit` | 20 | 1 to 200. |
| `since` | | Only articles published after this date. |
| `only_unread` | true | For `all`, `feed` and `folder`. |

Answer:

```yaml
count: 1
items:
  - id: 1200
    title: Newest article
    url: https://news.example.com/a/1200
    author: Jane Doe
    published: "2026-12-14T08:13:20+00:00"
    feed_id: 10
    feed: Example News
    folder: News
    unread: true
    starred: false
```

Morning summary with the five newest titles:

```yaml
script:
  morning_news:
    sequence:
      - action: nextcloud_news.get_items
        data:
          limit: 5
        response_variable: news
      - action: notify.notify
        data:
          title: "{{ states('sensor.nextcloud_news_alice_unread_articles') }} articles to read"
          message: >-
            {% for item in news['items'] %}• {{ item.title }} ({{ item.feed }})
            {% endfor %}
```

## Refresh

`nextcloud_news.refresh` reads Nextcloud News now. Without `config_entry_id`, every account is refreshed.
