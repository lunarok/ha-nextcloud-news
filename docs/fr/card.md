# Carte Lovelace

🇬🇧 [English version](../en/card.md)

L'intégration charge sa carte toute seule : aucune ressource Lovelace à ajouter. Après une mise à jour,
rechargez la page une fois (le fichier de la carte change d'adresse à chaque version).

## Ajouter la carte

Tableau de bord → **Modifier** → **Ajouter une carte** → **Nextcloud News** (ou une carte **Manuel**
avec le YAML ci-dessous).

```yaml
type: custom:nextcloud-news-card
# entry: <identifiant de l'entrée>   # par défaut : le compte de la personne connectée
title: Actualités
show_folders: true
show_items: true
max_items: 10
only_unread: true
```

| Option | Par défaut | Description |
|---|---|---|
| `entry` | le compte de la personne connectée | Compte affiché. Sans cette option, la carte affiche le compte [lié à la personne](configuration.md#lier-un-compte-à-une-personne) connectée, ou le seul compte. Fixez-la pour toujours afficher le même compte (par exemple sur une tablette partagée). |
| `title` | Nextcloud News | Titre de la carte. |
| `show_folders` | true | Arbre des dossiers et flux. |
| `show_items` | true | Derniers articles. |
| `max_items` | 10 | Nombre d'articles (de 1 à 100). |
| `only_unread` | true | Seulement les articles non lus. |

Toutes les options sont dans l'éditeur visuel.

## Ce qu'elle affiche

- **En-tête** : total des articles non lus (un appui ouvre Nextcloud News), favoris, une pastille rouge
  quand des flux sont en erreur, et **Tout marquer comme lu**.
- **Dossiers et flux** : les dossiers s'ouvrent d'un appui. Chaque flux affiche son favicon, ses non lus
  sous forme de barre, et ⚠ s'il est en erreur (l'erreur s'affiche au survol). Un appui sur un flux
  l'ouvre dans Nextcloud News. ✓ marque un flux ou un dossier comme lu.
- **Derniers articles** : titre (un appui ouvre l'article), flux, date relative, ☆ pour mettre en
  favori, ✓ pour marquer comme lu.

Marquer un flux, un dossier ou tout comme lu demande toujours une confirmation dans la carte.

## Quand plusieurs personnes partagent Home Assistant

Liez chaque compte à sa personne dans les [options](configuration.md#lier-un-compte-à-une-personne). Le
même tableau de bord montre alors à chacun ses propres articles. Quand une personne n'a pas de compte lié
et qu'il y a plusieurs comptes, la carte demande d'en choisir un dans ses options.
