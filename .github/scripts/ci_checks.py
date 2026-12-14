"""Repository checks run by the CI and the release workflows.

Usage:
    python .github/scripts/ci_checks.py translations
    python .github/scripts/ci_checks.py version [--latest-tag vX.Y.Z]
    python .github/scripts/ci_checks.py notes-check        (reads PR_BODY)
    python .github/scripts/ci_checks.py notes-extract      (reads PR_BODY, prints notes)
    python .github/scripts/ci_checks.py no-claude-links    (reads PR_TITLE, PR_BODY, COMMITS_FILE)
    python .github/scripts/ci_checks.py tag-matches TAG
    python .github/scripts/ci_checks.py changelog VERSION NOTES_FILE [CHANGELOG]

Untrusted text (PR title, body, commit messages) is passed through
environment variables or files, never interpolated into a shell command.
"""

from __future__ import annotations

from datetime import UTC, datetime
import json
import os
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
DOMAIN = "nextcloud_news"
INTEGRATION = ROOT / "custom_components" / DOMAIN
MANIFEST = INTEGRATION / "manifest.json"
LANGUAGES = ("en", "fr")
NOTE_SECTIONS = ("English", "Français")

SEMVER_RE = re.compile(
    r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)"
    r"(?:-((?:0|[1-9]\d*|\d*[A-Za-z-][0-9A-Za-z-]*)(?:\.(?:0|[1-9]\d*|\d*[A-Za-z-][0-9A-Za-z-]*))*))?$"
)
CLAUDE_LINK_RE = re.compile(r"claude\.ai|^\s*Claude-Session\s*:", re.IGNORECASE | re.MULTILINE)
COMMENT_RE = re.compile(r"<!--.*?-->", re.DOTALL)


class CheckError(Exception):
    """A check failed; the message explains why."""


# --- translations -----------------------------------------------------------


def flatten_keys(data: object, prefix: str = "") -> set[str]:
    """Return the dotted paths of all leaf values of a JSON object."""
    if isinstance(data, dict):
        keys: set[str] = set()
        for key, value in data.items():
            keys |= flatten_keys(value, f"{prefix}{key}.")
        return keys
    return {prefix.rstrip(".")}


def check_translations(integration: Path = INTEGRATION) -> None:
    """Check that every translation file has exactly the keys of strings.json."""
    reference = flatten_keys(json.loads((integration / "strings.json").read_text("utf-8")))
    problems: list[str] = []
    for lang in LANGUAGES:
        path = integration / "translations" / f"{lang}.json"
        if not path.exists():
            problems.append(f"{path.name}: missing file")
            continue
        keys = flatten_keys(json.loads(path.read_text("utf-8")))
        problems += [f"{path.name}: missing key {k}" for k in sorted(reference - keys)]
        problems += [f"{path.name}: unknown key {k}" for k in sorted(keys - reference)]
    if problems:
        raise CheckError("Translations differ from strings.json:\n  " + "\n  ".join(problems))


# --- versions ---------------------------------------------------------------


def parse_semver(version: str) -> tuple[int, int, int, tuple[tuple[int, int | str], ...]]:
    """Parse a SemVer string into a sortable key (pre-releases sort first)."""
    match = SEMVER_RE.match(version)
    if not match:
        raise CheckError(f"'{version}' is not a valid SemVer version (expected X.Y.Z)")
    major, minor, patch, pre = match.groups()
    if pre is None:
        # A release sorts after any pre-release of the same version.
        pre_key: tuple[tuple[int, int | str], ...] = ((2, 0),)
    else:
        pre_key = tuple((0, int(p)) if p.isdigit() else (1, p) for p in pre.split("."))
    return int(major), int(minor), int(patch), pre_key


def manifest_version(manifest: Path = MANIFEST) -> str:
    """Return the version declared in manifest.json."""
    return json.loads(manifest.read_text("utf-8"))["version"]


def latest_tag() -> str | None:
    """Return the highest vX.Y.Z tag of the repository, or None."""
    output = subprocess.run(
        ["git", "tag", "--list", "v*"], capture_output=True, text=True, check=True, cwd=ROOT
    ).stdout
    versions = []
    for tag in output.split():
        try:
            versions.append((parse_semver(tag[1:]), tag))
        except CheckError:
            continue
    return max(versions)[1] if versions else None


def check_version_bump(version: str, previous_tag: str | None) -> str:
    """Check that the version is valid SemVer and greater than the previous tag."""
    current = parse_semver(version)
    if previous_tag is None:
        return f"Version {version} (no previous release)."
    if current <= parse_semver(previous_tag.removeprefix("v")):
        raise CheckError(
            f"manifest.json version {version} must be greater than the latest release "
            f"{previous_tag}. Bump the version in {MANIFEST.relative_to(ROOT)}, "
            "or add the 'no-release' label if this PR must not be released."
        )
    return f"Version {version} > {previous_tag}."


def check_tag_matches(tag: str, version: str) -> None:
    """Check that a release tag matches the manifest version."""
    if tag != f"v{version}":
        raise CheckError(
            f"Tag {tag} does not match manifest.json version {version} (expected v{version})"
        )


# --- release notes ----------------------------------------------------------


def split_sections(body: str) -> dict[str, str]:
    """Return the level-2 sections of a Markdown text, without HTML comments."""
    body = COMMENT_RE.sub("", body or "").replace("\r\n", "\n")
    sections: dict[str, str] = {}
    current: str | None = None
    lines: list[str] = []
    for line in body.split("\n"):
        heading = re.match(r"^##\s+(.+?)\s*#*\s*$", line)
        if heading and not line.startswith("###"):
            if current is not None:
                sections[current] = "\n".join(lines).strip()
            current, lines = heading.group(1).strip(), []
        elif current is not None:
            lines.append(line)
    if current is not None:
        sections[current] = "\n".join(lines).strip()
    return sections


def has_content(section: str) -> bool:
    """Tell whether a notes section holds text beyond its sub-headings and empty bullets."""
    for line in section.split("\n"):
        text = line.strip()
        if not text or text.startswith("#"):
            continue
        if re.fullmatch(r"[-*+]\s*(\[[ xX]\])?\s*", text):
            continue
        if re.sub(r"^[-*+]\s*", "", text).lower().strip("_*() .") in {
            "none",
            "aucun",
            "aucune",
            "n/a",
        }:
            # "None" alone counts as empty: say what changed, not that nothing did.
            continue
        return True
    return False


def release_notes(body: str) -> dict[str, str]:
    """Return the English and French notes of a PR body, or raise if one is empty."""
    sections = split_sections(body)
    missing = [name for name in NOTE_SECTIONS if not has_content(sections.get(name, ""))]
    if missing:
        raise CheckError(
            "The PR description needs non-empty release notes in both sections "
            + " and ".join(f"'## {name}'" for name in NOTE_SECTIONS)
            + f". Empty or missing: {', '.join(missing)}."
        )
    return {name: sections[name] for name in NOTE_SECTIONS}


def clean_notes(text: str) -> str:
    """Drop sub-headings that have no content under them."""
    out: list[str] = []
    blocks = re.split(r"(?m)^(?=###\s)", text)
    for block in blocks:
        heading, _, rest = block.partition("\n")
        if heading.startswith("###") and not has_content(rest):
            continue
        out.append(block.strip())
    return "\n\n".join(b for b in out if b)


def format_notes(notes: dict[str, str]) -> str:
    """Format the bilingual notes for a GitHub release."""
    return "\n\n".join(f"## {name}\n\n{clean_notes(notes[name])}" for name in NOTE_SECTIONS) + "\n"


def update_changelog(changelog: Path, version: str, notes: str, date: str | None = None) -> bool:
    """Insert the notes of a version at the top of the changelog. Return False if already there."""
    date = date or datetime.now(UTC).strftime("%Y-%m-%d")
    header = (
        "# Changelog\n\nAll notable changes, in English and French.\n"
        "Toutes les évolutions notables, en anglais et en français.\n"
    )
    current = changelog.read_text("utf-8") if changelog.exists() else header
    if re.search(rf"(?m)^## {re.escape(version)} ", current):
        return False
    # Notes use "## English"; inside the changelog they sit one level below the version.
    shifted = re.sub(r"(?m)^(#{2,5}) ", r"#\1 ", notes.strip())
    entry = f"## {version} ({date})\n\n{shifted}\n"
    match = re.search(r"(?m)^## ", current)
    if match:
        updated = current[: match.start()] + entry + "\n" + current[match.start() :]
    else:
        updated = current.rstrip("\n") + "\n\n" + entry
    changelog.write_text(updated, "utf-8")
    return True


# --- links to Claude conversations ------------------------------------------


def find_claude_links(texts: dict[str, str]) -> list[str]:
    """Return a description of every text that links to a Claude conversation."""
    found = []
    for name, text in texts.items():
        for line in (text or "").splitlines():
            if CLAUDE_LINK_RE.search(line):
                found.append(f"{name}: {line.strip()[:120]}")
    return found


def read_commits(path: str | None) -> dict[str, str]:
    """Read commit messages separated by NUL characters, as 'git log -z' writes them."""
    if not path:
        return {}
    raw = Path(path).read_text("utf-8", errors="replace")
    commits = {}
    for chunk in raw.split("\0"):
        if chunk.strip():
            sha, _, message = chunk.strip().partition("\n")
            commits[f"commit {sha[:10]}"] = message
    return commits


# --- command line -----------------------------------------------------------


def main(argv: list[str]) -> int:
    """Run one check."""
    if not argv:
        print(__doc__)
        return 2
    command, args = argv[0], argv[1:]
    try:
        if command == "translations":
            check_translations()
            print("Translations: en.json and fr.json match strings.json.")
        elif command == "version":
            tag = args[1] if len(args) == 2 and args[0] == "--latest-tag" else latest_tag()
            print(check_version_bump(manifest_version(), tag))
        elif command == "notes-check":
            release_notes(os.environ.get("PR_BODY", ""))
            print("Release notes: English and French sections are filled in.")
        elif command == "notes-extract":
            sys.stdout.write(format_notes(release_notes(os.environ.get("PR_BODY", ""))))
        elif command == "no-claude-links":
            texts = {
                "PR title": os.environ.get("PR_TITLE", ""),
                "PR body": os.environ.get("PR_BODY", ""),
            }
            texts |= read_commits(os.environ.get("COMMITS_FILE"))
            found = find_claude_links(texts)
            if found:
                raise CheckError(
                    "Links to Claude conversations are not allowed "
                    "(claude.ai URL or Claude-Session line):\n  " + "\n  ".join(found)
                )
            print(f"No link to a Claude conversation in {len(texts)} texts.")
        elif command == "tag-matches":
            check_tag_matches(args[0], manifest_version())
            print(f"Tag {args[0]} matches manifest.json.")
        elif command == "changelog":
            changelog = Path(args[2]) if len(args) > 2 else ROOT / "CHANGELOG.md"
            notes = Path(args[1]).read_text("utf-8")
            changed = update_changelog(changelog, args[0], notes)
            print("CHANGELOG.md updated." if changed else "CHANGELOG.md already has this version.")
        else:
            print(f"Unknown command: {command}\n{__doc__}")
            return 2
    except CheckError as err:
        print(f"::error::{err}".replace("\n", "%0A"))
        print(err, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
