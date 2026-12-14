# Configuration

🇬🇧 [English version](../en/configuration.md)

## Ajouter un compte

**Paramètres → Appareils et services → Ajouter une intégration → Nextcloud News**.

| Champ | Description |
|---|---|
| URL de Nextcloud | Adresse du serveur, par exemple `https://cloud.example.com`. Un sous-chemin comme `https://example.com/nextcloud` est conservé. `index.php` et ce qui suit sont retirés. |
| Nom d'utilisateur | Votre identifiant de connexion Nextcloud. |
| Mot de passe d'application | Voir [Installation](installation.md#créer-un-mot-de-passe-dapplication). |
| Vérifier le certificat SSL | À désactiver seulement pour un certificat auto-signé. |
| Personne Home Assistant | Facultatif : la personne qui lit ce compte (voir plus bas). |

L'intégration vérifie le compte avant de l'enregistrer. Erreurs possibles :

| Erreur | À vérifier |
|---|---|
| Impossible de joindre le serveur | Adresse, certificat, reverse proxy (voir [Dépannage](troubleshooting.md)). |
| Identifiants refusés | Nom d'utilisateur et mot de passe d'application. |
| Application News introuvable | L'application News est installée et activée pour cet utilisateur. |
| Version trop ancienne | Mettre à jour l'application News. |

Chaque compte est un appareil. Vous pouvez ajouter plusieurs comptes, même sur le même serveur.

## Options

**Paramètres → Appareils et services → Nextcloud News → Configurer**.

| Option | Par défaut | Description |
|---|---|---|
| Fréquence de mise à jour | 15 min | Temps entre deux lectures de Nextcloud News. Une mise à jour fait 4 requêtes légères. |
| Flux les plus chargés dans le résumé | 5 | Nombre de flux dans l'attribut `summary` du capteur des flux les plus chargés. |
| Personne Home Assistant | aucune | Personne liée au compte. |
| Seuil d'alerte de non lus | 50 | Le capteur binaire *Au-dessus du seuil* s'allume au-delà de ce nombre d'articles non lus. |
| Capteurs par dossier | désactivé | Un capteur d'articles non lus par dossier de News (voir [Entités](entities.md#capteurs-par-dossier)). |
| Mots-clés | vide | Mots à surveiller dans le titre des nouveaux articles (voir plus bas). |
| Notifier les mots-clés trouvés | activé | Affiche une notification Home Assistant quand un nouvel article contient un mot-clé. |
| Seuil d'erreurs d'un flux | 10 | Une réparation est signalée pour un flux après ce nombre de mises à jour en échec (voir plus bas). |

L'intégration se recharge quand les options changent.

## Mots-clés

Saisissez des mots-clés séparés par des virgules ou des retours à la ligne, par exemple
`noyau, Home Assistant, météo`. Chaque mise à jour les cherche dans le titre des nouveaux articles non
lus (les 20 plus récents au plus) :

- mots entiers seulement (`linux` ne trouve pas `linuxfr`), sans tenir compte de la casse ni des
  accents (`meteo` trouve `Météo`) ;
- un mot trouvé émet l'événement `nextcloud_news_keyword_found` (voir [Entités](entities.md#événements))
  et affiche une notification qui liste les articles trouvés, sauf si l'option de notification est
  désactivée.

Comme pour `nextcloud_news_new_items`, rien n'est cherché à la première mise à jour après un démarrage.

## Réparations pour les flux en échec

Quand un flux échoue à se mettre à jour au moins *Seuil d'erreurs d'un flux* fois de suite,
**Paramètres → Réparations** l'affiche avec son adresse et sa dernière erreur, et un lien vers le flux
dans News. Corrigez ou supprimez le flux dans News : la réparation disparaît à la première mise à jour
qui le voit fonctionner.

## Lier un compte à une personne

Chaque compte peut être lié à un utilisateur Home Assistant, affiché avec le nom de sa personne. Alors :

- les actions lancées par cette personne sans `config_entry_id` agissent sur son compte (un « tout marquer comme lu » depuis son téléphone ne touche jamais le compte de quelqu'un d'autre) ;
- la [carte Lovelace](card.md) affiche le compte de la personne connectée.

Une personne ne peut être liée qu'à un seul compte. Le lien se change dans les options.

## Réauthentification et reconfiguration

- Si Nextcloud refuse le mot de passe d'application (révoqué, expiré), Home Assistant affiche une notification **Réauthentifier** : saisissez un nouveau mot de passe d'application.
- **⋮ → Reconfigurer** change le mot de passe d'application ou la vérification du certificat. L'adresse du serveur et le nom d'utilisateur identifient le compte : seule la forme de l'adresse peut changer (barre finale, `index.php`). Pour un autre serveur ou un autre nom d'utilisateur, ajoutez un nouveau compte.
