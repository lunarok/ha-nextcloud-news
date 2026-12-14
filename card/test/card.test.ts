import { beforeEach, describe, expect, it, vi } from "vitest";

import "../src/index";
import { relativeTime } from "../src/i18n";
import type { NewsData } from "../src/types";

const DATA: NewsData = {
  entry_id: "entry1",
  title: "alice (cloud.example.com)",
  news_url: "https://cloud.example.com/index.php/apps/news/",
  unread_entity: "sensor.nextcloud_news_alice_unread_articles",
  unread: 12,
  starred: 3,
  feeds_in_error: 1,
  folders: [
    {
      id: 1,
      name: "Tech",
      unread: 6,
      feeds: [
        { id: 11, title: "Example Blog", unread: 3, favicon: null, link: null, errors: 0, last_error: null, pinned: false },
        { id: 12, title: "Linux Weekly", unread: 3, favicon: null, link: null, errors: 0, last_error: null, pinned: false },
      ],
    },
  ],
  feeds: [{ id: 13, title: "Broken Feed", unread: 1, favicon: null, link: null, errors: 12, last_error: "HTTP 500", pinned: false }],
  items: [
    {
      id: 1200,
      title: "Newest article",
      url: "https://news.example.com/a/1200",
      author: null,
      published: new Date(Date.now() - 2 * 3600 * 1000).toISOString(),
      feed_id: 10,
      feed: "Example News",
      folder: "News",
      unread: true,
      starred: false,
    },
  ],
};

function makeHass(language = "en") {
  return {
    language,
    locale: { language },
    states: {
      "sensor.nextcloud_news_alice_unread_articles": {
        entity_id: "sensor.nextcloud_news_alice_unread_articles",
        state: "12",
        last_updated: "2026-12-14T10:00:00Z",
        attributes: {},
      },
    },
    callWS: vi.fn(async () => structuredClone(DATA)),
    callService: vi.fn(async () => undefined),
  };
}

async function render(language = "en", config: Record<string, unknown> = {}) {
  const card = document.createElement("nextcloud-news-card") as any;
  card.setConfig({ type: "custom:nextcloud-news-card", ...config });
  const hass = makeHass(language);
  card.hass = hass;
  document.body.appendChild(card);
  await card.updateComplete;
  await new Promise((r) => setTimeout(r, 0));
  await card.updateComplete;
  return { card, hass, root: card.shadowRoot as ShadowRoot };
}

describe("nextcloud-news-card", () => {
  beforeEach(() => {
    document.body.innerHTML = "";
  });

  it("is listed in the card picker", () => {
    expect(window.customCards?.some((c) => c.type === "nextcloud-news-card")).toBe(true);
  });

  it("renders totals, folders, feeds and articles", async () => {
    const { root, hass } = await render();
    expect(hass.callWS).toHaveBeenCalledWith({ type: "nextcloud_news/data", max_items: 10, only_unread: true });
    const text = root.textContent ?? "";
    expect(root.querySelector(".total")?.textContent).toBe("12");
    expect(text).toContain("★ 3");
    expect(text).toContain("Tech");
    expect(text).toContain("Broken Feed");
    expect(text).toContain("Newest article");
    expect(text).toContain("2 hours ago");
    expect(root.querySelector(".dot")).not.toBeNull();
    expect(root.querySelector(".in-error")).not.toBeNull();
    // Folders start closed.
    expect(text).not.toContain("Linux Weekly");
  });

  it("speaks French", async () => {
    const { root } = await render("fr");
    const text = root.textContent ?? "";
    expect(text).toContain("non lus");
    expect(text).toContain("Tout marquer comme lu");
    expect(text).toContain("il y a 2 heures");
  });

  it("passes the chosen account and asks before marking everything as read", async () => {
    const { root, hass, card } = await render("en", { entry: "entry1", max_items: 5 });
    expect(hass.callWS).toHaveBeenCalledWith({ type: "nextcloud_news/data", max_items: 5, only_unread: true, entry_id: "entry1" });

    (root.querySelector(".counts button") as HTMLButtonElement).click();
    await card.updateComplete;
    expect(hass.callService).not.toHaveBeenCalled();
    (root.querySelector(".confirm button.primary") as HTMLButtonElement).click();
    await card.updateComplete;
    expect(hass.callService).toHaveBeenCalledWith("nextcloud_news", "mark_read", { config_entry_id: "entry1", all: true });
  });

  it("marks an article as read and stars it", async () => {
    const { root, hass, card } = await render();
    (root.querySelector(".item .star") as HTMLButtonElement).click();
    await card.updateComplete;
    expect(hass.callService).toHaveBeenCalledWith("nextcloud_news", "star", { config_entry_id: "entry1", item_ids: [1200] });
    const buttons = root.querySelectorAll(".item button.icon");
    (buttons[buttons.length - 1] as HTMLButtonElement).click();
    await card.updateComplete;
    expect(hass.callService).toHaveBeenCalledWith("nextcloud_news", "mark_read", { config_entry_id: "entry1", item_ids: [1200] });
    expect(root.textContent).not.toContain("Newest article");
  });

  it("explains when the user has no account", async () => {
    const card = document.createElement("nextcloud-news-card") as any;
    card.setConfig({ type: "custom:nextcloud-news-card" });
    const hass = makeHass("en");
    hass.callWS = vi.fn(async () => {
      throw { code: "no_account", message: "No account" };
    });
    card.hass = hass;
    document.body.appendChild(card);
    await new Promise((r) => setTimeout(r, 0));
    await card.updateComplete;
    expect(card.shadowRoot.textContent).toContain("choose one in the card options");
  });
});

describe("relativeTime", () => {
  it("formats in both languages", () => {
    const now = Date.parse("2026-12-14T12:00:00Z");
    expect(relativeTime("en", "2026-12-14T11:59:30Z", now)).toBe("just now");
    expect(relativeTime("en", "2026-12-12T12:00:00Z", now)).toBe("2 days ago");
    expect(relativeTime("fr", "2026-12-14T11:00:00Z", now)).toBe("il y a 1 heure");
    expect(relativeTime("en", null, now)).toBe("");
  });
});
