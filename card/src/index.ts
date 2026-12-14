import { NextcloudNewsCard } from "./card";
import { NextcloudNewsCardEditor } from "./editor";
import { t } from "./i18n";

declare global {
  interface Window {
    customCards?: { type: string; name: string; description: string; preview?: boolean; documentationURL?: string }[];
  }
}

if (!customElements.get("nextcloud-news-card")) {
  customElements.define("nextcloud-news-card", NextcloudNewsCard);
}
if (!customElements.get("nextcloud-news-card-editor")) {
  customElements.define("nextcloud-news-card-editor", NextcloudNewsCardEditor);
}

const lang = document.documentElement.lang || navigator.language;
window.customCards = window.customCards ?? [];
if (!window.customCards.some((c) => c.type === "nextcloud-news-card")) {
  window.customCards.push({
    type: "nextcloud-news-card",
    name: t(lang, "name"),
    description: t(lang, "description"),
    preview: false,
    documentationURL: "https://github.com/lunarok/ha-nextcloud-news/blob/main/docs/en/card.md",
  });
}
