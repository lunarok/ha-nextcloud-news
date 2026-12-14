import { LitElement, css, html, nothing, type PropertyValues, type TemplateResult } from "lit";

import { language, relativeTime, t, type Key } from "./i18n";
import type { CardConfig, Feed, Folder, Hass, Item, NewsData } from "./types";

const DOMAIN = "nextcloud_news";

type Pending = { kind: "all" } | { kind: "feed"; id: number } | { kind: "folder"; id: number };

export class NextcloudNewsCard extends LitElement {
  static properties = {
    hass: { attribute: false },
    _config: { state: true },
    _data: { state: true },
    _error: { state: true },
    _open: { state: true },
    _pending: { state: true },
  };

  hass?: Hass;
  _config?: CardConfig;
  _data?: NewsData;
  _error?: string;
  _open: Set<number> = new Set();
  _pending?: Pending;
  private _lastUpdate?: string;
  private _loading = false;

  static getConfigElement(): HTMLElement {
    return document.createElement("nextcloud-news-card-editor");
  }

  static getStubConfig(): Partial<CardConfig> {
    return { show_folders: true, show_items: true, max_items: 10, only_unread: true };
  }

  setConfig(config: CardConfig): void {
    if (!config) throw new Error("Invalid configuration");
    const previous = this._config;
    this._config = { show_folders: true, show_items: true, max_items: 10, only_unread: true, ...config };
    if (previous && JSON.stringify(previous) !== JSON.stringify(this._config)) {
      this._lastUpdate = undefined;
      void this._load();
    }
  }

  getCardSize(): number {
    return 2 + (this._config?.show_folders ? 3 : 0) + (this._config?.show_items ? 4 : 0);
  }

  private _t(key: Key): string {
    return t(this.hass?.locale?.language ?? this.hass?.language, key);
  }

  protected updated(changed: PropertyValues): void {
    if (!changed.has("hass") || !this.hass) return;
    const entity = this._data?.unread_entity ? this.hass.states[this._data.unread_entity] : undefined;
    const stamp = entity?.last_updated ?? (this._data ? this._lastUpdate : "first");
    if (stamp !== this._lastUpdate) {
      this._lastUpdate = stamp;
      void this._load();
    }
  }

  async _load(): Promise<void> {
    if (!this.hass || !this._config || this._loading) return;
    this._loading = true;
    try {
      const msg: Record<string, unknown> = {
        type: `${DOMAIN}/data`,
        max_items: this._config.show_items ? this._config.max_items ?? 10 : 0,
        only_unread: this._config.only_unread ?? true,
      };
      if (this._config.entry) msg.entry_id = this._config.entry;
      this._data = await this.hass.callWS<NewsData>(msg);
      this._error = undefined;
      const entity = this._data.unread_entity ? this.hass.states[this._data.unread_entity] : undefined;
      this._lastUpdate = entity?.last_updated ?? this._lastUpdate;
    } catch (err) {
      const e = err as { code?: string; message?: string };
      this._error = e.code === "no_account" ? this._t("no_account") : e.message ?? String(err);
    } finally {
      this._loading = false;
    }
  }

  private async _call(service: string, data: Record<string, unknown>): Promise<void> {
    if (!this.hass || !this._data) return;
    await this.hass.callService(DOMAIN, service, { config_entry_id: this._data.entry_id, ...data });
  }

  private async _confirm(): Promise<void> {
    const pending = this._pending;
    this._pending = undefined;
    if (!pending) return;
    if (pending.kind === "all") await this._call("mark_read", { all: true });
    if (pending.kind === "feed") await this._call("mark_read", { feed: pending.id });
    if (pending.kind === "folder") await this._call("mark_read", { folder: pending.id });
  }

  private async _markItem(item: Item): Promise<void> {
    if (this._data) {
      // Hide it at once; the next update brings the real state.
      this._data = { ...this._data, items: this._data.items.filter((i) => i.id !== item.id) };
    }
    await this._call("mark_read", { item_ids: [item.id] });
  }

  private async _toggleStar(item: Item): Promise<void> {
    if (this._data) {
      this._data = {
        ...this._data,
        items: this._data.items.map((i) => (i.id === item.id ? { ...i, starred: !i.starred } : i)),
      };
    }
    await this._call(item.starred ? "unstar" : "star", { item_ids: [item.id] });
  }

  private _toggleFolder(id: number): void {
    const open = new Set(this._open);
    if (open.has(id)) open.delete(id);
    else open.add(id);
    this._open = open;
  }

  protected render(): TemplateResult {
    const config = this._config;
    if (!config) return html``;
    const data = this._data;
    return html`
      <ha-card>
        ${this._renderHeader(data)}
        ${this._error ? html`<div class="message error">${this._error}</div>` : nothing}
        ${!data && !this._error ? html`<div class="message">${this._t("loading")}</div>` : nothing}
        ${data && this._pending ? this._renderConfirm() : nothing}
        ${data && config.show_folders ? this._renderTree(data) : nothing}
        ${data && config.show_items ? this._renderItems(data.items) : nothing}
      </ha-card>
    `;
  }

  private _renderHeader(data?: NewsData): TemplateResult {
    const title = this._config?.title ?? this._t("name");
    return html`
      <div class="header">
        <div class="title">
          ${title}
          ${data && data.feeds_in_error > 0
            ? html`<span class="dot" title="${data.feeds_in_error} ${this._t("feeds_in_error")}"></span>`
            : nothing}
        </div>
        ${data
          ? html`<div class="counts">
              <a class="total" href="${data.news_url}" target="_blank" rel="noreferrer" title="${this._t("open")}"
                >${data.unread}</a
              >
              <span class="label">${this._t("unread")}</span>
              <span class="starred">★ ${data.starred}</span>
              ${data.unread > 0
                ? html`<button class="text" @click=${() => (this._pending = { kind: "all" })}>
                    ${this._t("mark_all_read")}
                  </button>`
                : nothing}
            </div>`
          : nothing}
      </div>
    `;
  }

  private _renderConfirm(): TemplateResult {
    const pending = this._pending!;
    const fr = language(this.hass?.locale?.language ?? this.hass?.language) === "fr";
    const colon = fr ? " : " : ": ";
    let target = this._t("mark_all_read");
    if (pending.kind === "feed") target = `${this._t("mark_read")}${colon}${this._feedTitle(pending.id)}`;
    if (pending.kind === "folder") target = `${this._t("mark_read")}${colon}${this._folderName(pending.id)}`;
    return html`<div class="confirm">
      <span>${target}${fr ? " ?" : "?"}</span>
      <button class="text" @click=${() => (this._pending = undefined)}>${this._t("cancel")}</button>
      <button class="primary" @click=${() => this._confirm()}>${this._t("confirm")}</button>
    </div>`;
  }

  private _feedTitle(id: number): string {
    const all = [...(this._data?.feeds ?? []), ...(this._data?.folders ?? []).flatMap((f) => f.feeds)];
    return all.find((f) => f.id === id)?.title ?? String(id);
  }

  private _folderName(id: number): string {
    return this._data?.folders.find((f) => f.id === id)?.name ?? String(id);
  }

  private _renderTree(data: NewsData): TemplateResult {
    const max = Math.max(1, ...data.folders.flatMap((f) => f.feeds.map((x) => x.unread)), ...data.feeds.map((f) => f.unread));
    const folders = data.folders.filter((f) => f.feeds.length > 0);
    return html`<div class="section">
      <div class="section-title">${this._t("folders")}</div>
      ${folders.map((folder) => this._renderFolder(data, folder, max))}
      ${data.feeds.length
        ? html`<div class="folder">
            <div class="folder-row static"><span class="name">${this._t("no_folder")}</span></div>
            ${data.feeds.map((feed) => this._renderFeed(data, feed, max))}
          </div>`
        : nothing}
    </div>`;
  }

  private _renderFolder(data: NewsData, folder: Folder, max: number): TemplateResult {
    const open = this._open.has(folder.id);
    const errors = folder.feeds.some((f) => f.errors > 0);
    return html`<div class="folder">
      <div class="folder-row" @click=${() => this._toggleFolder(folder.id)}>
        <span class="chevron">${open ? "▾" : "▸"}</span>
        <span class="name">${folder.name}</span>
        ${errors ? html`<span class="dot small"></span>` : nothing}
        <span class="count">${folder.unread}</span>
        ${folder.unread > 0
          ? html`<button
              class="icon"
              title="${this._t("mark_read")}"
              @click=${(e: Event) => {
                e.stopPropagation();
                this._pending = { kind: "folder", id: folder.id };
              }}
            >
              ✓
            </button>`
          : html`<span class="icon-space"></span>`}
      </div>
      ${open ? folder.feeds.map((feed) => this._renderFeed(data, feed, max)) : nothing}
    </div>`;
  }

  private _renderFeed(data: NewsData, feed: Feed, max: number): TemplateResult {
    return html`<div class="feed ${feed.errors > 0 ? "in-error" : ""}" title="${feed.last_error ?? ""}">
      ${feed.favicon ? html`<img class="favicon" src="${feed.favicon}" alt="" loading="lazy" />` : html`<span class="favicon"></span>`}
      <a class="name" href="${data.news_url}feed/${feed.id}" target="_blank" rel="noreferrer">${feed.title}</a>
      ${feed.errors > 0 ? html`<span class="warn">⚠</span>` : nothing}
      <span class="bar"><span style="width:${Math.round((feed.unread / max) * 100)}%"></span></span>
      <span class="count">${feed.unread}</span>
      ${feed.unread > 0
        ? html`<button class="icon" title="${this._t("mark_read")}" @click=${() => (this._pending = { kind: "feed", id: feed.id })}>
            ✓
          </button>`
        : html`<span class="icon-space"></span>`}
    </div>`;
  }

  private _renderItems(items: Item[]): TemplateResult {
    const lang = this.hass?.locale?.language ?? this.hass?.language;
    return html`<div class="section">
      <div class="section-title">${this._t("latest")}</div>
      ${items.length === 0 ? html`<div class="message">${this._t("nothing")}</div>` : nothing}
      ${items.map(
        (item) => html`<div class="item ${item.unread ? "" : "read"}">
          <div class="item-text">
            <a class="item-title" href="${item.url ?? "#"}" target="_blank" rel="noreferrer">${item.title}</a>
            <div class="item-meta">${item.feed ?? ""} · ${relativeTime(lang, item.published)}</div>
          </div>
          <button
            class="icon star ${item.starred ? "on" : ""}"
            title="${this._t(item.starred ? "unstar" : "star")}"
            @click=${() => this._toggleStar(item)}
          >
            ${item.starred ? "★" : "☆"}
          </button>
          ${item.unread
            ? html`<button class="icon" title="${this._t("mark_read")}" @click=${() => this._markItem(item)}>✓</button>`
            : html`<span class="icon-space"></span>`}
        </div>`,
      )}
    </div>`;
  }

  static styles = css`
    ha-card {
      padding: 12px 16px 16px;
    }
    a {
      color: inherit;
      text-decoration: none;
    }
    a:hover {
      text-decoration: underline;
    }
    .header {
      display: flex;
      flex-direction: column;
      gap: 4px;
    }
    .title {
      font-size: 1.1em;
      font-weight: 500;
      display: flex;
      align-items: center;
      gap: 8px;
    }
    .counts {
      display: flex;
      align-items: baseline;
      gap: 8px;
      flex-wrap: wrap;
    }
    .total {
      font-size: 2.4em;
      font-weight: 600;
      line-height: 1.1;
      color: var(--primary-color);
    }
    .label,
    .starred,
    .item-meta,
    .section-title {
      color: var(--secondary-text-color);
    }
    .starred {
      margin-right: auto;
    }
    .dot {
      width: 10px;
      height: 10px;
      border-radius: 50%;
      background: var(--error-color, #db4437);
      display: inline-block;
    }
    .dot.small {
      width: 8px;
      height: 8px;
    }
    .section {
      margin-top: 12px;
    }
    .section-title {
      font-size: 0.85em;
      text-transform: uppercase;
      letter-spacing: 0.04em;
      margin-bottom: 4px;
    }
    .folder-row,
    .feed,
    .item {
      display: flex;
      align-items: center;
      gap: 8px;
      min-height: 32px;
    }
    .folder-row {
      cursor: pointer;
      font-weight: 500;
    }
    .folder-row.static {
      cursor: default;
    }
    .feed {
      padding-left: 20px;
    }
    .name {
      flex: 1;
      min-width: 0;
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
    }
    .feed .name {
      flex: 0 1 45%;
    }
    .favicon {
      width: 16px;
      height: 16px;
      flex: none;
      border-radius: 3px;
    }
    .bar {
      flex: 1;
      height: 6px;
      border-radius: 3px;
      background: var(--divider-color, rgba(127, 127, 127, 0.2));
      overflow: hidden;
    }
    .bar span {
      display: block;
      height: 100%;
      background: var(--primary-color);
    }
    .in-error .bar span {
      background: var(--error-color, #db4437);
    }
    .warn {
      color: var(--error-color, #db4437);
    }
    .count {
      min-width: 2.5em;
      text-align: right;
      font-variant-numeric: tabular-nums;
    }
    .item {
      padding: 4px 0;
      border-top: 1px solid var(--divider-color, rgba(127, 127, 127, 0.2));
    }
    .item-text {
      flex: 1;
      min-width: 0;
    }
    .item-title {
      display: block;
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
    }
    .item.read .item-title {
      color: var(--secondary-text-color);
    }
    .item-meta {
      font-size: 0.85em;
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
    }
    button {
      font: inherit;
      color: inherit;
      background: none;
      border: none;
      cursor: pointer;
      border-radius: 6px;
    }
    button.icon,
    .icon-space {
      width: 32px;
      height: 32px;
      flex: none;
    }
    button.icon:hover,
    button.text:hover {
      background: var(--secondary-background-color, rgba(127, 127, 127, 0.15));
    }
    button.text {
      color: var(--primary-color);
      padding: 4px 8px;
    }
    button.primary {
      background: var(--primary-color);
      color: var(--text-primary-color, #fff);
      padding: 4px 12px;
    }
    .star.on {
      color: var(--warning-color, #ffa600);
    }
    .confirm {
      display: flex;
      align-items: center;
      gap: 8px;
      flex-wrap: wrap;
      margin-top: 8px;
      padding: 8px;
      border-radius: 8px;
      background: var(--secondary-background-color, rgba(127, 127, 127, 0.1));
    }
    .confirm span {
      flex: 1;
    }
    .message {
      padding: 8px 0;
      color: var(--secondary-text-color);
    }
    .message.error {
      color: var(--error-color, #db4437);
    }
  `;
}
