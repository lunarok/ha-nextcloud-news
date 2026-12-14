const STRINGS = {
  en: {
    name: "Nextcloud News",
    description: "Unread articles, feeds and folders of Nextcloud News, with mark as read.",
    unread: "unread",
    starred: "starred",
    feeds_in_error: "feeds in error",
    folders: "Folders and feeds",
    no_folder: "Without folder",
    latest: "Latest articles",
    nothing: "Nothing to read",
    mark_read: "Mark as read",
    mark_all_read: "Mark all as read",
    confirm: "Confirm",
    cancel: "Cancel",
    star: "Star",
    unstar: "Unstar",
    open: "Open in Nextcloud News",
    loading: "Loading…",
    no_account: "No Nextcloud News account for you: choose one in the card options.",
    error: "Error",
    just_now: "just now",
    entry: "Account",
    entry_auto: "Account of the logged-in person",
    title: "Title",
    show_folders: "Show folders and feeds",
    show_items: "Show the latest articles",
    max_items: "Number of articles",
    only_unread: "Only unread articles",
  },
  fr: {
    name: "Nextcloud News",
    description: "Articles non lus, flux et dossiers de Nextcloud News, avec marquer comme lu.",
    unread: "non lus",
    starred: "favoris",
    feeds_in_error: "flux en erreur",
    folders: "Dossiers et flux",
    no_folder: "Sans dossier",
    latest: "Derniers articles",
    nothing: "Rien à lire",
    mark_read: "Marquer comme lu",
    mark_all_read: "Tout marquer comme lu",
    confirm: "Confirmer",
    cancel: "Annuler",
    star: "Mettre en favori",
    unstar: "Retirer des favoris",
    open: "Ouvrir dans Nextcloud News",
    loading: "Chargement…",
    no_account: "Aucun compte Nextcloud News pour vous : choisissez-en un dans les options de la carte.",
    error: "Erreur",
    just_now: "à l'instant",
    entry: "Compte",
    entry_auto: "Compte de la personne connectée",
    title: "Titre",
    show_folders: "Afficher les dossiers et flux",
    show_items: "Afficher les derniers articles",
    max_items: "Nombre d'articles",
    only_unread: "Seulement les articles non lus",
  },
} as const;

export type Key = keyof (typeof STRINGS)["en"];

export function language(lang: string | undefined): "en" | "fr" {
  return lang?.toLowerCase().startsWith("fr") ? "fr" : "en";
}

export function t(lang: string | undefined, key: Key): string {
  return STRINGS[language(lang)][key];
}

export function relativeTime(lang: string | undefined, iso: string | null, now = Date.now()): string {
  if (!iso) return "";
  const seconds = Math.round((new Date(iso).getTime() - now) / 1000);
  if (Math.abs(seconds) < 60) return t(lang, "just_now");
  const rtf = new Intl.RelativeTimeFormat(language(lang), { numeric: "auto" });
  const units: [Intl.RelativeTimeFormatUnit, number][] = [
    ["day", 86400],
    ["hour", 3600],
    ["minute", 60],
  ];
  for (const [unit, size] of units) {
    if (Math.abs(seconds) >= size) return rtf.format(Math.round(seconds / size), unit);
  }
  return t(lang, "just_now");
}
