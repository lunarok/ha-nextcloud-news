import { LitElement, html, nothing, type TemplateResult } from "lit";

import { t, type Key } from "./i18n";
import type { Account, CardConfig, Hass } from "./types";

const AUTO = "";

export class NextcloudNewsCardEditor extends LitElement {
  static properties = {
    hass: { attribute: false },
    _config: { state: true },
    _accounts: { state: true },
  };

  hass?: Hass;
  _config?: CardConfig;
  _accounts?: Account[];

  setConfig(config: CardConfig): void {
    this._config = config;
  }

  protected updated(): void {
    if (this.hass && !this._accounts) {
      this._accounts = [];
      this.hass
        .callWS<{ accounts: Account[] }>({ type: "nextcloud_news/accounts" })
        .then((result) => (this._accounts = result.accounts))
        .catch(() => (this._accounts = []));
    }
  }

  private _schema(): unknown[] {
    const lang = this.hass?.locale?.language ?? this.hass?.language;
    const options = [
      { value: AUTO, label: t(lang, "entry_auto") },
      ...(this._accounts ?? []).map((a) => ({
        value: a.entry_id,
        label: a.person ? `${a.title} (${a.person})` : a.title,
      })),
    ];
    return [
      { name: "entry", selector: { select: { mode: "dropdown", options } } },
      { name: "title", selector: { text: {} } },
      {
        type: "grid",
        name: "",
        schema: [
          { name: "show_folders", selector: { boolean: {} } },
          { name: "show_items", selector: { boolean: {} } },
          { name: "max_items", selector: { number: { min: 1, max: 100, mode: "box" } } },
          { name: "only_unread", selector: { boolean: {} } },
        ],
      },
    ];
  }

  private _label = (field: { name: string }): string =>
    t(this.hass?.locale?.language ?? this.hass?.language, field.name as Key);

  private _changed(ev: CustomEvent<{ value: CardConfig }>): void {
    const config: CardConfig = { ...ev.detail.value };
    if (!config.entry) delete config.entry;
    if (!config.title) delete config.title;
    this.dispatchEvent(new CustomEvent("config-changed", { detail: { config }, bubbles: true, composed: true }));
  }

  protected render(): TemplateResult | typeof nothing {
    if (!this.hass || !this._config) return nothing;
    return html`<ha-form
      .hass=${this.hass}
      .data=${{ entry: AUTO, show_folders: true, show_items: true, max_items: 10, only_unread: true, ...this._config }}
      .schema=${this._schema()}
      .computeLabel=${this._label}
      @value-changed=${this._changed}
    ></ha-form>`;
  }
}
