# FAQ

🇬🇧 [English version](../en/faq.md)

## Comment remplacer des capteurs REST qui lisent `/feeds` ?

| Capteur REST | Entité Nextcloud News |
|---|---|
| Somme des `unreadCount` | Articles non lus `sensor.nextcloud_news_alice_articles_non_lus` (même unité, `measurement`) |
| Chaîne « Titre (n) · Titre (n) » | Attribut `summary` de `sensor.nextcloud_news_alice_flux_les_plus_charges` |
| Modèle « plus de 50 non lus » | `binary_sensor.nextcloud_news_alice_au_dessus_du_seuil` (seuil dans les options) |

Exemple de message du soir :

```yaml
{% set flux = state_attr('sensor.nextcloud_news_alice_flux_les_plus_charges', 'summary') %}
📰 {{ states('sensor.nextcloud_news_alice_articles_non_lus') }} articles à lire dans Nextcloud News ({{ flux or 'aucun' }})
```

L'historique des anciens capteurs n'est pas repris. Un graphique de statistiques sur 30 jours fonctionne sur le nouveau capteur dès son premier jour.

## À quelle fréquence Nextcloud est-il interrogé ?

Toutes les 15 minutes par défaut (option), avec 4 requêtes légères : état, flux, dossiers, 20 derniers articles non lus. L'action `refresh` le lit tout de suite.

## L'intégration met-elle à jour les flux ?

Non. Nextcloud met à jour les flux avec ses tâches de fond. L'intégration lit News et marque des articles, c'est tout.

## Plusieurs utilisateurs Nextcloud ?

Ajoutez un compte par utilisateur. Chacun a son appareil et ses entités. Liez chaque compte à sa
[personne](configuration.md#lier-un-compte-à-une-personne) : la carte et les actions utilisent alors
le compte de la personne connectée.

## Comment recevoir une notification sur le téléphone pour un sujet ?

Ajoutez le sujet aux [mots-clés](configuration.md#mots-clés), puis envoyez la notification depuis une
automatisation sur l'événement `nextcloud_news_keyword_found` :

```yaml
automation:
  - alias: "Mot-clé dans Nextcloud News"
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

Désactivez *Notifier les mots-clés trouvés* si vous voulez seulement la notification sur le téléphone.
