export interface HassEntity {
  entity_id: string;
  state: string;
  last_updated: string;
  attributes: Record<string, unknown>;
}

export interface Hass {
  states: Record<string, HassEntity>;
  language?: string;
  locale?: { language: string };
  user?: { id: string };
  callWS<T>(msg: Record<string, unknown>): Promise<T>;
  callService(domain: string, service: string, data?: Record<string, unknown>): Promise<unknown>;
}

export interface CardConfig {
  type: string;
  entry?: string;
  title?: string;
  show_folders?: boolean;
  show_items?: boolean;
  max_items?: number;
  only_unread?: boolean;
}

export interface Feed {
  id: number;
  title: string;
  unread: number;
  favicon: string | null;
  link: string | null;
  errors: number;
  last_error: string | null;
  pinned: boolean;
}

export interface Folder {
  id: number;
  name: string;
  unread: number;
  feeds: Feed[];
}

export interface Item {
  id: number;
  title: string;
  url: string | null;
  author: string | null;
  published: string | null;
  feed_id: number;
  feed: string | null;
  folder: string | null;
  unread: boolean;
  starred: boolean;
}

export interface NewsData {
  entry_id: string;
  title: string;
  news_url: string;
  unread_entity: string | null;
  unread: number;
  starred: number;
  feeds_in_error: number;
  folders: Folder[];
  feeds: Feed[];
  items: Item[];
}

export interface Account {
  entry_id: string;
  title: string;
  person: string | null;
  is_current_user: boolean;
}
