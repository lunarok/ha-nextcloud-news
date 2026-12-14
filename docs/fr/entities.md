# Entités

🇬🇧 [English version](../en/entities.md)

Les identifiants ci-dessous supposent le nom d'appareil par défaut `Nextcloud News (alice)`. Avec Home Assistant en français, les identifiants suivent les noms français (par exemple `sensor.nextcloud_news_alice_articles_non_lus`).

## Capteurs

| Entité | État | Attributs |
|---|---|---|
| Articles non lus | Total des articles non lus (`measurement`, statistiques long terme). | |
| Flux les plus chargés | Titre du flux qui a le plus de non lus, inconnu quand tout est lu. | `feeds` : tous les flux avec des non lus, du plus chargé au moins chargé : `title`, `unread`, `url`, `favicon`, `folder`. `summary` : les premiers flux (option) sous la forme `Titre (n) · Titre (n)`, vide quand tout est lu. Ni l'un ni l'autre n'est enregistré dans l'historique. |
| Dernier article | Titre de l'article non lu le plus récent. | `id`, `feed`, `url`, `author`, `published`. |
| Articles favoris | Nombre d'articles favoris. | |
| Flux (diagnostic) | Nombre de flux. | |
| Version de News (diagnostic, désactivé par défaut) | Version de l'application News. | |

Les titres de flux qu'un site répète deux fois (« SiteSite ») sont affichés une seule fois. Pour changer
un titre pour de bon, utilisez [rename_feed](actions.md#renommer-un-flux).

## Capteurs par dossier

Avec l'option *Capteurs par dossier*, chaque dossier de News a un capteur d'articles non lus, par
exemple `sensor.nextcloud_news_alice_non_lus_tech` pour un dossier nommé « Tech » : son état est le
nombre de non lus des flux du dossier (`measurement`), ses attributs sont `folder_id` et `feeds`
(`title`, `unread`, non enregistré). Les capteurs des nouveaux dossiers apparaissent à la mise à jour
suivante, ceux des dossiers supprimés sont retirés. Les flux hors dossier ne comptent que dans
*Articles non lus*.

## Capteurs binaires

| Entité | Allumé quand | Attributs |
|---|---|---|
| Au-dessus du seuil | Les non lus dépassent le seuil (option). | `threshold` |
| Flux en erreur (`problem`) | Au moins un flux a échoué à ses dernières mises à jour. | `feeds` : `title`, `errors`, `last_error`, `url`. |
| Santé de News (`problem`, diagnostic) | News signale un avertissement : cron non configuré, mauvais jeu de caractères de la base. | `cron_misconfigured`, `db_charset_incorrect` |

## Événements

| Événement | Quand | Données |
|---|---|---|
| `nextcloud_news_new_items` | Une mise à jour trouve des articles non lus plus récents que la précédente (parmi les 20 plus récents). | `config_entry_id`, `count`, `feeds` (titres), `items` (mêmes champs que [get_items](actions.md#lire-des-articles)). |
| `nextcloud_news_feed_error` | Un flux passe de 0 à 1 erreur de mise à jour ou plus. | `config_entry_id`, `feed_id`, `title`, `url`, `errors`, `last_error`. |
| `nextcloud_news_keyword_found` | Un nouvel article non lu a un [mot-clé](configuration.md#mots-clés) dans son titre (un événement par article). | `config_entry_id`, `keyword`, `item` (mêmes champs que [get_items](actions.md#lire-des-articles)). |

Aucun événement n'est émis à la première mise à jour après un démarrage.

```yaml
automation:
  - alias: "Prévenir des nouveaux articles"
    triggers:
      - trigger: event
        event_type: nextcloud_news_new_items
    actions:
      - action: notify.notify
        data:
          title: "{{ trigger.event.data.count }} nouveaux articles"
          message: "{{ trigger.event.data.feeds | join(', ') }}"
```
