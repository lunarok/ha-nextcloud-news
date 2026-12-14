# FAQ

🇫🇷 [Version française](../fr/faq.md)

## How do I replace REST sensors that read `/feeds`?

| REST sensor | Nextcloud News entity |
|---|---|
| Sum of `unreadCount` | `sensor.nextcloud_news_alice_unread_articles` (same unit, `measurement`) |
| "Title (n) · Title (n)" string | `summary` attribute of `sensor.nextcloud_news_alice_busiest_feeds` |
| Template "more than 50 unread" | `binary_sensor.nextcloud_news_alice_above_threshold` (threshold in the options) |

Example of an evening message:

```yaml
{% set feeds = state_attr('sensor.nextcloud_news_alice_busiest_feeds', 'summary') %}
📰 {{ states('sensor.nextcloud_news_alice_unread_articles') }} articles to read in Nextcloud News ({{ feeds or 'none' }})
```

The history of the old sensors is not transferred. A 30-day statistics graph works on the new unread sensor from its first day.

## How often is Nextcloud queried?

Every 15 minutes by default (option), with 4 light requests: status, feeds, folders, 20 newest unread articles. The `refresh` action reads it right away.

## Does it update the feeds?

No. Nextcloud updates the feeds with its background jobs. The integration only reads News and marks articles.

## Several Nextcloud users?

Add one account per user. Each one has its own device and entities. Link each account to its
[person](configuration.md#link-an-account-to-a-person): the card and the actions then use the account
of the person who is logged in.

## How do I get a phone notification for a topic?

Add the topic to the [keywords](configuration.md#keywords), then send the notification from an
automation on the `nextcloud_news_keyword_found` event:

```yaml
automation:
  - alias: "Keyword in Nextcloud News"
    triggers:
      - trigger: event
        event_type: nextcloud_news_keyword_found
    actions:
      - action: notify.notify
        data:
          title: "{{ trigger.event.data.keyword }}"
          message: "{{ trigger.event.data.item.title }}"
          data:
            url: "{{ trigger.event.data.item.url }}"
```

Turn off *Notify keyword matches* if you only want the phone notification.
