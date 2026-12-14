# CLAUDE.md

Guidance for Claude (and any contributor) working in this repository.

## What this is

`nextcloud_news`: a Home Assistant custom integration (HACS) for the Nextcloud
**News** app (RSS reader), with its own Lovelace card. Not affiliated with
Nextcloud GmbH; do not use the Nextcloud logo.

- Integration code: `custom_components/nextcloud_news/`
- Tests: `tests/` (`pytest-homeassistant-custom-component`)
- CI and release helpers: `.github/scripts/ci_checks.py`, `.github/workflows/`

## Hard rules

1. **Public repository, no personal context.** No real IP address, hostname,
   person name, real entity ID, password, token or key anywhere: code, tests,
   fixtures, screenshots, docs, release notes. Use neutral values:
   `192.0.2.10`, `example.com`, `cloud.example.com`, "alice", "Bedroom",
   "Living room". Recorded API fixtures must be anonymized.
2. **No link to a Claude conversation** in commits, pull requests, releases or
   docs: no `Claude-Session:` line, no `claude.ai` URL. CI fails otherwise
   (`no-claude-links` job). A `Co-Authored-By` trailer is fine.
3. Code, identifiers and comments in **English**. User-facing text (UI,
   docs, release notes) in **English and French**.
4. Project context lives outside the repository; do not add planning notes here.

## Integration conventions

- Config flow only (no YAML), data update coordinator, stable `unique_id`,
  `has_entity_name = True`, `translation_key` on every entity, diagnostics with
  redacted secrets, repairs (`issue_registry`) for problems the user must fix.
  Target the **Silver** tier of the Integration Quality Scale.
- Every `HomeAssistantError` uses `translation_domain` / `translation_key`.
- Translations: `strings.json` is the reference; `translations/en.json` and
  `translations/fr.json` must have exactly the same keys (CI checks it). Every
  config flow field has a `data_description` in both languages.
- News API: `https://<nextcloud>/index.php/apps/news/api/v1-3` (fall back to
  `v1-2`), Basic auth with a Nextcloud app password. It must work behind a
  reverse proxy.

## Versions, pull requests and releases

- **Every PR bumps `version` in `manifest.json`** (SemVer) above the latest
  `vX.Y.Z` tag, and fills both `## English` and `## Français` sections of the
  PR template (New features / Fixes / Breaking changes). CI fails otherwise.
- Label **`no-release`**: for PRs that must not be released (CI, docs, repo
  housekeeping, dependency bumps). No version bump and no release notes are
  required, and nothing is released on merge.
- On merge into `main`, `release-on-merge.yml` creates the tag `v<version>`
  and the GitHub release (notes = the two PR sections), then calls
  `release.yml`, which checks the tag, builds `nextcloud_news.zip` (attached to
  the release, `zip_release` in `hacs.json`) and prepends the notes to
  `CHANGELOG.md`. `release.yml` also runs on a release published by hand.
- GitHub Actions: use current major versions running on Node.js 24
  (`actions/checkout@v7`, `actions/setup-python@v7`). Never pass PR text into a
  shell command directly: go through `env:`.

## Commands

```bash
python -m venv .venv && . .venv/bin/activate   # Python 3.14
pip install -r requirements_test.txt
ruff format . && ruff check --fix .
pytest -q
python .github/scripts/ci_checks.py translations
python .github/scripts/ci_checks.py version
```

## To do when the related feature lands

- Icon and logo (0.1): add the `brand/` folder of the integration, then remove
  `ignore: brands` from the HACS job in `ci.yml`.
- Lovelace card (0.2): build and test it in `ci.yml`, build it in `release.yml`
  before the zip (add `actions/setup-node` at its current major version).
