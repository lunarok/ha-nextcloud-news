# Actions

🇬🇧 [English version](../en/actions.md)

`config_entry_id` (le compte) est facultatif sur toutes les actions : par défaut, le compte
[lié à la personne](configuration.md#lier-un-compte-à-une-personne) qui lance l'action, ou le seul compte.
Les flux et dossiers se désignent par identifiant ou par titre exact (sans tenir compte des majuscules).

## Marquer comme lu

`nextcloud_news.mark_read` : indiquez un seul choix parmi `feed`, `folder`, `item_ids` ou `all`.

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

Marquer un flux, un dossier ou tout comme lu couvre les articles connus à la dernière mise à jour.

## Favoris

```yaml
action: nextcloud_news.star
data:
  item_ids: [1201]
```

`nextcloud_news.unstar` prend les mêmes champs.

## Lire des articles

`nextcloud_news.get_items` renvoie des articles, du plus récent au plus ancien. À utiliser avec `response_variable`.

| Champ | Par défaut | Description |
|---|---|---|
| `type` | `unread` | `unread` (non lus), `starred` (favoris), `all` (tous), `feed` (un flux) ou `folder` (un dossier). |
| `feed` / `folder` | | Pour `feed` et `folder`. |
| `limit` | 20 | De 1 à 200. |
| `since` | | Seulement les articles publiés après cette date. |
| `only_unread` | true | Pour `all`, `feed` et `folder`. |

Réponse :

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

Résumé du matin avec les cinq titres les plus récents :

```yaml
script:
  resume_actualites:
    sequence:
      - action: nextcloud_news.get_items
        data:
          limit: 5
        response_variable: news
      - action: notify.notify
        data:
          title: "{{ states('sensor.nextcloud_news_alice_articles_non_lus') }} articles à lire"
          message: >-
            {% for item in news['items'] %}• {{ item.title }} ({{ item.feed }})
            {% endfor %}
```

## Renommer un flux

`nextcloud_news.rename_feed` renomme un flux dans Nextcloud News même : toutes les applications qui lisent News voient le nouveau titre.

```yaml
action: nextcloud_news.rename_feed
data:
  feed: "Articles"
  title: "Clubic"
```

## Actualiser

`nextcloud_news.refresh` lit Nextcloud News tout de suite. Sans `config_entry_id`, tous les comptes sont actualisés.
