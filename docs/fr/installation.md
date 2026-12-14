# Installation

🇬🇧 [English version](../en/installation.md)

## Prérequis

- Home Assistant 2026.10 ou plus récent.
- Un serveur Nextcloud avec l'application **News** activée pour votre utilisateur. L'API v1-3 est nécessaire (News 15 ou plus récent).
- Un **mot de passe d'application** Nextcloud (voir plus bas).

## Avec HACS (recommandé)

1. Ouvrez HACS, menu **⋮ → Dépôts personnalisés**.
2. Ajoutez `https://github.com/lunarok/ha-nextcloud-news`, catégorie **Intégration**.
3. Cherchez **Nextcloud News**, installez-la, puis redémarrez Home Assistant.

## Installation manuelle

1. Téléchargez `nextcloud_news.zip` depuis la [dernière version](https://github.com/lunarok/ha-nextcloud-news/releases/latest).
2. Décompressez-le dans `config/custom_components/nextcloud_news/`.
3. Redémarrez Home Assistant.

## Créer un mot de passe d'application

1. Dans Nextcloud, ouvrez **Paramètres personnels → Sécurité**.
2. Sous **Appareils et sessions**, saisissez un nom comme « Home Assistant » et choisissez **Créer un nouveau mot de passe d'application**.
3. Copiez le mot de passe : il n'est affiché qu'une fois.

Un mot de passe d'application se révoque à tout moment sans changer le mot de passe du compte.

Étape suivante : [Configuration](configuration.md).
