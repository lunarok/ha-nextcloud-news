"""Tests for the repository checks used by the CI and the release workflows."""

import importlib.util
import json
from pathlib import Path
import sys

import pytest

_PATH = Path(__file__).resolve().parents[1] / ".github" / "scripts" / "ci_checks.py"
_SPEC = importlib.util.spec_from_file_location("ci_checks", _PATH)
ci = importlib.util.module_from_spec(_SPEC)
sys.modules["ci_checks"] = ci
_SPEC.loader.exec_module(ci)

TEMPLATE_BODY = """
<!-- Describe the change -->
## English

### New features
-
### Fixes
-
### Breaking changes
-

## Français

### Nouveautés
-
### Corrections
-
### Changements cassants
-
"""

FILLED_BODY = """
Some context for reviewers.

## English

### New features
- Config flow skeleton.
### Fixes
-
### Breaking changes
- None

## Français

### Nouveautés
- Squelette du config flow.
### Corrections
-
### Changements cassants
- Aucun
"""


def test_repository_translations_match() -> None:
    ci.check_translations()


def test_translations_detect_missing_and_unknown_keys(tmp_path: Path) -> None:
    (tmp_path / "translations").mkdir()
    (tmp_path / "strings.json").write_text(json.dumps({"a": {"b": "x", "c": "y"}}))
    (tmp_path / "translations" / "en.json").write_text(json.dumps({"a": {"b": "x", "c": "y"}}))
    (tmp_path / "translations" / "fr.json").write_text(json.dumps({"a": {"b": "x", "d": "z"}}))
    with pytest.raises(ci.CheckError) as err:
        ci.check_translations(tmp_path)
    assert "fr.json: missing key a.c" in str(err.value)
    assert "fr.json: unknown key a.d" in str(err.value)
    assert "en.json" not in str(err.value)


@pytest.mark.parametrize(
    ("version", "tag"),
    [("0.0.1", None), ("0.1.0", "v0.0.9"), ("1.0.0", "v1.0.0-beta.2"), ("0.10.0", "v0.9.0")],
)
def test_version_bump_accepted(version: str, tag: str | None) -> None:
    ci.check_version_bump(version, tag)


@pytest.mark.parametrize(
    ("version", "tag"),
    [
        ("0.1.0", "v0.1.0"),
        ("0.1.0", "v0.2.0"),
        ("1.0.0-beta.1", "v1.0.0"),
        ("1.0", None),
        ("v1.0.0", None),
    ],
)
def test_version_bump_refused(version: str, tag: str | None) -> None:
    with pytest.raises(ci.CheckError):
        ci.check_version_bump(version, tag)


def test_tag_matches() -> None:
    ci.check_tag_matches("v0.1.0", "0.1.0")
    with pytest.raises(ci.CheckError):
        ci.check_tag_matches("0.1.0", "0.1.0")


def test_empty_template_is_refused() -> None:
    with pytest.raises(ci.CheckError) as err:
        ci.release_notes(TEMPLATE_BODY)
    assert "English, Français" in str(err.value)


def test_one_empty_language_is_refused() -> None:
    body = FILLED_BODY.split("## Français", maxsplit=1)[0] + "## Français\n\n### Nouveautés\n-\n"
    with pytest.raises(ci.CheckError) as err:
        ci.release_notes(body)
    assert "Empty or missing: Français." in str(err.value)


def test_notes_are_extracted_without_empty_subsections() -> None:
    notes = ci.format_notes(ci.release_notes(FILLED_BODY))
    assert notes == (
        "## English\n\n### New features\n- Config flow skeleton.\n\n"
        "## Français\n\n### Nouveautés\n- Squelette du config flow.\n"
    )


def test_changelog_is_prepended_once(tmp_path: Path) -> None:
    changelog = tmp_path / "CHANGELOG.md"
    notes = ci.format_notes(ci.release_notes(FILLED_BODY))
    assert ci.update_changelog(changelog, "0.0.1", notes, date="2026-12-14")
    assert ci.update_changelog(changelog, "0.0.2", notes, date="2026-12-15")
    assert not ci.update_changelog(changelog, "0.0.2", notes)
    text = changelog.read_text()
    assert text.index("## 0.0.2 (2026-12-15)") < text.index("## 0.0.1 (2026-12-14)")
    assert "### English" in text
    assert "#### New features" in text


@pytest.mark.parametrize(
    "text",
    [
        "See https://claude.ai/code/session_123",
        "Fix\n\nClaude-Session: https://example.com/x",
        "fix\n  claude-session: abc",
        "CLAUDE.AI/chat",
    ],
)
def test_claude_links_are_found(text: str) -> None:
    assert ci.find_claude_links({"commit": text})


@pytest.mark.parametrize(
    "text",
    [
        "Co-Authored-By: Claude <noreply@anthropic.com>",
        "Update CLAUDE.md rules",
        "Generated with [Claude Code](https://claude.com/claude-code)",
    ],
)
def test_allowed_texts(text: str) -> None:
    assert not ci.find_claude_links({"commit": text})


def test_read_commits(tmp_path: Path) -> None:
    path = tmp_path / "commits"
    path.write_text("abc123\nFirst\n\nbody\0def456\nSecond\0")
    assert ci.read_commits(str(path)) == {
        "commit abc123": "First\n\nbody",
        "commit def456": "Second",
    }
