# Configuration

🇫🇷 [Version française](../fr/configuration.md)

## Add an account

**Settings → Devices & services → Add integration → Nextcloud News**.

| Field | Description |
|---|---|
| Nextcloud URL | Address of the server, for example `https://cloud.example.com`. A sub-path such as `https://example.com/nextcloud` is kept. `index.php` and anything after it is removed. |
| Username | Your Nextcloud login name. |
| App password | See [Installation](installation.md#create-an-app-password). |
| Verify the SSL certificate | Turn it off only for a self-signed certificate. |
| Home Assistant person | Optional: the person who reads this account (see below). |

The integration checks the account before saving it. Possible errors:

| Error | What to check |
|---|---|
| Cannot connect | Address, certificate, reverse proxy (see [Troubleshooting](troubleshooting.md)). |
| Credentials refused | Username and app password. |
| News app not found | The News app is installed and enabled for this user. |
| Version too old | Update the News app. |

Each account is one device. You can add several accounts, even on the same server.

## Options

**Settings → Devices & services → Nextcloud News → Configure**.

| Option | Default | Description |
|---|---|---|
| Update interval | 15 min | Time between two reads of Nextcloud News. One update makes 4 light requests. |
| Busiest feeds in the summary | 5 | Number of feeds in the `summary` attribute of the busiest feeds sensor. |
| Home Assistant person | none | Person linked to the account. |
| Unread alert threshold | 50 | The *Above threshold* binary sensor turns on above this number of unread articles. |

The integration reloads when the options change.

## Link an account to a person

Each account can be linked to a Home Assistant user, shown with the name of its person. Then:

- actions run by this person without `config_entry_id` act on their account (a "mark all as read" from their phone never touches someone else's account);
- the Lovelace card (coming in 0.2) shows the account of the person who is logged in.

A person can be linked to one account only. Change the link in the options.

## Reauthentication and reconfiguration

- If Nextcloud refuses the app password (revoked, expired), Home Assistant shows a **Reauthenticate** notification: enter a new app password.
- **⋮ → Reconfigure** changes the app password or the certificate check. The server and the username identify the account and cannot change: add a new account instead.
