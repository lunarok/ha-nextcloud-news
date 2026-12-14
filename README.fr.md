<img src="custom_components/nextcloud_news/brand/logo@2x.png" alt="Nextcloud News pour Home Assistant" height="96">

# Nextcloud News pour Home Assistant

🇬🇧 [English version](README.md)

Une intégration personnalisée Home Assistant (HACS) pour l'application
[Nextcloud News](https://apps.nextcloud.com/apps/news) (lecteur de flux RSS) : articles non lus, flux
les plus chargés, flux en erreur, dernier article, événements pour les nouveaux articles et les
mots-clés surveillés, réparations pour les flux en échec, actions pour marquer les articles comme lus,
les mettre en favoris ou les lire dans un script, et une carte Lovelace.

> Ce projet n'est ni affilié à Nextcloud GmbH, ni approuvé par elle.

## Fonctions

- **Capteurs** : articles non lus (statistiques long terme), flux les plus chargés (liste complète et
  résumé `Titre (n) · Titre (n)`), dernier article, articles favoris, non lus par dossier (option).
- **Capteurs binaires** : au-dessus d'un seuil de non lus, flux en erreur (avec la dernière erreur),
  santé de News.
- **Actions** : `mark_read` (flux, dossier, articles ou tout), `star` / `unstar`, `get_items`
  (réponse avec titres, flux, liens, dates), `rename_feed`, `refresh`.
- **Événements** : `nextcloud_news_new_items`, `nextcloud_news_feed_error`,
  `nextcloud_news_keyword_found`.
- **Mots-clés** surveillés dans le titre des nouveaux articles, avec notification au choix.
- **Réparations** pour les flux qui échouent sans cesse.
- **Carte Lovelace**, chargée automatiquement : total des non lus, arbre des dossiers et flux, derniers
  articles, marquer comme lu et favoris.
- **Un compte par personne** : liez chaque compte à une personne Home Assistant ; la carte et les
  actions utilisent alors le compte de la personne connectée.
- Configuration par l'interface avec vérification de la connexion, réauthentification,
  reconfiguration, options, diagnostics.
- Anglais et français.

## Installation (HACS)

1. Dans HACS, ajoutez ce dépôt comme dépôt personnalisé (catégorie *Intégration*).
2. Installez **Nextcloud News** et redémarrez Home Assistant.
3. Allez dans **Paramètres → Appareils et services → Ajouter une intégration → Nextcloud News**.

Il faut un **mot de passe d'application** Nextcloud (Paramètres personnels → Sécurité), pas le mot de
passe de votre compte.

## Documentation

[Documentation complète](docs/fr/README.md) : [installation](docs/fr/installation.md),
[configuration](docs/fr/configuration.md), [entités et événements](docs/fr/entities.md),
[actions avec exemples](docs/fr/actions.md), [carte Lovelace](docs/fr/card.md), [dépannage](docs/fr/troubleshooting.md),
[FAQ](docs/fr/faq.md) (dont le remplacement des capteurs REST).

## Contribuer

Voir [CLAUDE.md](CLAUDE.md) pour les règles du dépôt : chaque pull request monte la version de
`manifest.json` et remplit les notes de version en anglais et en français du modèle de pull request,
sauf si elle porte le label `no-release`. Chaque pull request fusionnée est publiée automatiquement.

## Licence

[GPL-3.0](LICENSE)
