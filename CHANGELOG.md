# Changelog

All notable changes, in English and French.
Toutes les évolutions notables, en anglais et en français.

## 1.0.0 (2026-12-14)

### English

#### New features

- First stable version: config flow, sensors (including per folder), binary sensors, actions, events, keywords, repairs, person link and Lovelace card.
- FAQ: how to send a phone notification for a keyword.

#### Fixes

- The Reconfigure form no longer says the server address can change: only its form can (trailing slash, `index.php`). For another server or username, add a new account.
- Diagnostics also remove the keywords.
- Documentation: README and indexes list every feature, troubleshooting mentions repairs, French folder sensor example uses the real entity ID.

### Français

#### Nouveautés

- Première version stable : configuration par l'interface, capteurs (dont par dossier), capteurs binaires, actions, événements, mots-clés, réparations, lien avec une personne et carte Lovelace.
- FAQ : comment envoyer une notification sur le téléphone pour un mot-clé.

#### Corrections

- Le formulaire Reconfigurer n'annonce plus que l'adresse du serveur peut changer : seule sa forme le peut (barre finale, `index.php`). Pour un autre serveur ou un autre utilisateur, ajoutez un nouveau compte.
- Les diagnostics retirent aussi les mots-clés.
- Documentation : le README et les sommaires listent toutes les fonctions, le dépannage parle des réparations, l'exemple de capteur par dossier en français utilise le vrai identifiant d'entité.

## 0.3.0 (2026-12-14)

### English

#### New features

- Option **Folder sensors**: one unread articles sensor per News folder, added and removed with the folders.
- Option **Keywords**: words watched in the titles of new unread articles (whole words, case and accents ignored). Each match fires `nextcloud_news_keyword_found` and, unless turned off, a notification lists the matching articles.
- **Repairs**: a feed failing at least *Feed error threshold* times (10 by default) shows up in Settings → Repairs with its address, its last error and a link to News. The repair goes away once the feed works again.

### Français

#### Nouveautés

- Option **Capteurs par dossier** : un capteur d'articles non lus par dossier de News, ajouté et retiré avec les dossiers.
- Option **Mots-clés** : mots surveillés dans le titre des nouveaux articles non lus (mots entiers, sans tenir compte de la casse ni des accents). Chaque mot trouvé émet `nextcloud_news_keyword_found` et, sauf si c'est désactivé, une notification liste les articles trouvés.
- **Réparations** : un flux qui échoue au moins *Seuil d'erreurs d'un flux* fois (10 par défaut) apparaît dans Paramètres → Réparations avec son adresse, sa dernière erreur et un lien vers News. La réparation disparaît dès que le flux refonctionne.

## 0.2.0 (2026-12-14)

### English

#### New features
- Nextcloud News Lovelace card, loaded automatically: unread total, folders and feeds tree, latest articles, mark as read (article, feed, folder or everything, with confirmation) and star, visual editor, English and French.
- Without an account in its options, the card shows the account of the person who is logged in.

### Français

#### Nouveautés
- Carte Lovelace Nextcloud News, chargée automatiquement : total des non lus, arbre des dossiers et flux, derniers articles, marquer comme lu (article, flux, dossier ou tout, avec confirmation) et favoris, éditeur visuel, anglais et français.
- Sans compte dans ses options, la carte affiche le compte de la personne connectée.

## 0.1.1 (2026-12-14)

### English

#### New features
- Link a Nextcloud News account to a Home Assistant person: actions run by this person use their account by default.
- New action to rename a feed in Nextcloud News.

#### Fixes
- Feed titles repeated twice by some sites are shown once.

### Français

#### Nouveautés
- Liaison d'un compte Nextcloud News à une personne Home Assistant : les actions lancées par cette personne utilisent son compte par défaut.
- Nouvelle action pour renommer un flux dans Nextcloud News.

#### Corrections
- Les titres de flux répétés deux fois par certains sites sont affichés une seule fois.

## 0.1.0 (2026-12-14)

### English

#### New features
- Icon and logo of the integration, light and dark.
- Full documentation in English and French, with YAML examples and a guide to replace REST sensors.

### Français

#### Nouveautés
- Icône et logo de l'intégration, en clair et en sombre.
- Documentation complète en anglais et en français, avec des exemples YAML et un guide pour remplacer des capteurs REST.

## 0.0.3 (2026-12-14)

### English

#### New features
- Actions: mark as read (a feed, a folder, articles or everything), star and unstar articles, get articles (for a morning summary with titles), refresh now.
- Events when new unread articles arrive and when a feed starts failing.
- Latest article sensor, with its feed, link, author and date.

### Français

#### Nouveautés
- Actions : marquer comme lu (un flux, un dossier, des articles ou tout), mettre en favori et retirer des favoris, lire des articles (pour un résumé du matin avec les titres), actualiser tout de suite.
- Événements à l'arrivée de nouveaux articles non lus et quand un flux commence à échouer.
- Capteur du dernier article, avec son flux, son lien, son auteur et sa date.

## 0.0.2 (2026-12-14)

### English

#### New features
- Connection check when adding an account, with clear errors (server unreachable, credentials refused, News app missing, version too old); reauthentication and reconfiguration.
- Options: update interval, number of feeds in the summary, unread alert threshold.
- Sensors: unread articles, busiest feeds (full list and summary in attributes), starred articles, number of feeds, News version.
- Binary sensors: above the unread threshold, feeds in error, News health (cron warning).
- Diagnostics with secrets and feed details redacted.

### Français

#### Nouveautés
- Vérification de la connexion à l'ajout d'un compte, avec des erreurs claires (serveur injoignable, identifiants refusés, application News absente, version trop ancienne) ; réauthentification et reconfiguration.
- Options : fréquence de mise à jour, nombre de flux dans le résumé, seuil d'alerte de non lus.
- Capteurs : articles non lus, flux les plus chargés (liste complète et résumé en attributs), articles favoris, nombre de flux, version de News.
- Capteurs binaires : au-dessus du seuil de non lus, flux en erreur, santé de News (avertissement cron).
- Diagnostics avec secrets et détails des flux masqués.

## 0.0.1 (2026-12-14)

### English

#### New features
- Project skeleton of the Nextcloud News integration: it can be added from the UI (URL, username, app password) but does not create entities yet.
- Automatic release of every merged pull request, with bilingual release notes and a zip for HACS.

### Français

#### Nouveautés
- Socle de l'intégration Nextcloud News : elle peut être ajoutée depuis l'interface (URL, utilisateur, mot de passe d'application) mais ne crée pas encore d'entité.
- Publication automatique de chaque pull request fusionnée, avec des notes de version bilingues et un zip pour HACS.
