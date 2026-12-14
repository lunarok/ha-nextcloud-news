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

L'intégration se recharge quand les options changent.

## Lier un compte à une personne

Chaque compte peut être lié à un utilisateur Home Assistant, affiché avec le nom de sa personne. Alors :

- les actions lancées par cette personne sans `config_entry_id` agissent sur son compte (un « tout marquer comme lu » depuis son téléphone ne touche jamais le compte de quelqu'un d'autre) ;
- la carte Lovelace (prévue pour la 0.2) affiche le compte de la personne connectée.

Une personne ne peut être liée qu'à un seul compte. Le lien se change dans les options.

## Réauthentification et reconfiguration

- Si Nextcloud refuse le mot de passe d'application (révoqué, expiré), Home Assistant affiche une notification **Réauthentifier** : saisissez un nouveau mot de passe d'application.
- **⋮ → Reconfigurer** change le mot de passe d'application ou la vérification du certificat. Le serveur et le nom d'utilisateur identifient le compte et ne peuvent pas changer : ajoutez plutôt un nouveau compte.
