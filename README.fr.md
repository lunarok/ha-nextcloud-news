# Nextcloud News pour Home Assistant

🇬🇧 [English version](README.md)

Une intégration personnalisée Home Assistant (HACS) pour l'application
[Nextcloud News](https://apps.nextcloud.com/apps/news) : articles non lus, flux et dossiers, flux en
erreur, derniers articles, et actions pour marquer les articles comme lus. Elle est livrée avec sa
propre carte Lovelace.

> **État : en développement.** Déjà disponible : articles non lus, flux les plus chargés, favoris, flux
> en erreur, seuil de non lus, santé de News, dernier article, actions et événements. La carte
> Lovelace et la documentation arrivent ensuite.

> Ce projet n'est ni affilié à Nextcloud GmbH, ni approuvé par elle.

## Installation (HACS)

1. Dans HACS, ajoutez ce dépôt comme dépôt personnalisé (catégorie *Intégration*).
2. Installez **Nextcloud News** et redémarrez Home Assistant.
3. Allez dans **Paramètres → Appareils et services → Ajouter une intégration → Nextcloud News**.

Il faut un **mot de passe d'application** Nextcloud (Paramètres personnels → Sécurité), pas le mot de
passe de votre compte.

## Contribuer

Voir [CLAUDE.md](CLAUDE.md) pour les règles du dépôt : chaque pull request monte la version de
`manifest.json` et remplit les notes de version en anglais et en français du modèle de pull request,
sauf si elle porte le label `no-release`. Chaque pull request fusionnée est publiée automatiquement.

## Licence

[GPL-3.0](LICENSE)
