# Dépannage

🇬🇧 [English version](../en/troubleshooting.md)

## Impossible de joindre le serveur

- Ouvrez `https://<votre serveur>/index.php/apps/news/api` dans un navigateur : la réponse doit être une liste JSON de niveaux d'API qui contient `v1-3`, par exemple `{"apiLevels":["v1-2","v1-3","v2"]}`.
- Certificat auto-signé : désactivez **Vérifier le certificat SSL** (Reconfigurer).
- Derrière un **reverse proxy** (Traefik, nginx, Caddy…) : l'en-tête `Authorization` doit arriver jusqu'à Nextcloud. Si le proxy ajoute sa propre authentification (basic auth, forward auth, SSO), excluez-en `/index.php/apps/news/api/`, sinon c'est le proxy qui répond à la place de Nextcloud.
- Une page HTML au lieu de JSON (page de connexion, page d'erreur) est signalée comme « impossible de joindre le serveur ».

## Identifiants refusés

- Utilisez un **mot de passe d'application**, pas le mot de passe du compte (obligatoire avec la double authentification).
- Vérifiez l'identifiant de connexion : il peut différer du nom affiché.

## Flux en erreur

Le capteur binaire *Flux en erreur* liste les flux qui échouent avec la dernière erreur. Corrigez le flux dans Nextcloud News (adresse, site en panne). Le compteur d'erreurs revient à 0 après une mise à jour réussie du flux. Un flux qui échoue au moins *Seuil d'erreurs d'un flux* fois (option, 10 par défaut) apparaît aussi dans **Paramètres → Réparations**.

## Santé de News

*Cron mal configuré* signifie que les flux ne sont pas mis à jour en arrière-plan : réglez les tâches de fond de Nextcloud en mode **cron**.

## Diagnostics

**Paramètres → Appareils et services → Nextcloud News → ⋮ → Télécharger les diagnostics**. L'adresse, le nom d'utilisateur, le mot de passe, la personne liée, les mots-clés et les titres des flux sont retirés.

## Journal de débogage

```yaml
logger:
  logs:
    custom_components.nextcloud_news: debug
```
