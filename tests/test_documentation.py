"""Keep installation examples in sync with the release being built."""

import re
import tomllib
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
VERSION = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]["version"]
IMAGE = "ghcr.io/alexalexandrow/odobot:"
EXAMPLES = re.compile(
    rf"(?:{re.escape(IMAGE)}|odobot/releases/tag/|odobot-)"
    r"(v\d+(?:\.\d+){2,3})"
)


@pytest.mark.parametrize("file", sorted(ROOT.glob("docker-compose*.yml")), ids=lambda p: p.name)
def test_compose_image(file: Path) -> None:
    assert [line.strip() for line in file.read_text().splitlines() if IMAGE in line] == [
        f"image: {IMAGE}v{VERSION}"
    ]


def test_quick_start_includes_current_truenas_yaml() -> None:
    quick_start = (ROOT / "README.md").read_text().split("## Quick start\n", 1)[1]
    section = quick_start.split("\n## ", 1)[0]
    template = (ROOT / "docker-compose.truenas.yml").read_text()
    assert f"```yaml\n{template}```" in section


def test_installation_examples() -> None:
    for path in [ROOT / "README.md", *(ROOT / "docs/installation").glob("*.md")]:
        examples = EXAMPLES.findall(path.read_text())
        if path.name == "README.md":
            assert examples
        assert set(examples) <= {f"v{VERSION}"}, path


def test_detect_stale_example() -> None:
    assert EXAMPLES.findall("odobot-v1.1.9.1-linux-arm64.tar.gz") == ["v1.1.9.1"]


def test_odobot_identity() -> None:
    from bot.i18n import get_text
    from bot.languages import SUPPORTED_LANGUAGES

    for lang in SUPPORTED_LANGUAGES:
        for key in ("welcome", "start_no_vehicle", "help_title"):
            assert "OdoBot" in get_text(key, lang)
    assert 'org.opencontainers.image.title="OdoBot"' in (ROOT / "Dockerfile").read_text()
    catalog = ROOT / "catalog/ix-dev/community/odobot"
    assert "title: OdoBot" in (catalog / "app.yaml").read_text()
    assert IMAGE.rstrip(":") in (catalog / "ix_values.yaml").read_text()


def test_distribution_terms() -> None:
    project = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]
    assert project["license"] == "AGPL-3.0-only"
    assert 'org.opencontainers.image.licenses="AGPL-3.0-only"' in (ROOT / "Dockerfile").read_text()
    assert "GNU AFFERO GENERAL PUBLIC LICENSE" in (ROOT / "LICENSE").read_text()
    assert "Copyright (c) 2026 Eddie Barzi" in (ROOT / "LICENSES/MIT.txt").read_text()
    assert "AGPL-3.0-only" in (ROOT / "README.md").read_text()


def test_command_reference_tracks_registry() -> None:
    from bot.command_catalog import COMMAND_CATALOG

    text = (ROOT / "docs/commands.md").read_text()
    table = text.split("## Commands reference\n", 1)[1].split("###", 1)[0]
    documented = set(re.findall(r"^\| `/(\w+)", table, re.MULTILINE))
    assert documented == {cmd.name for cmd in COMMAND_CATALOG if cmd.show_in_help}


def test_language_matrix_tracks_registry() -> None:
    from bot.languages import SUPPORTED_LANGUAGES

    text = (ROOT / "docs/localization.md").read_text()
    rows = re.findall(r"^\| ([^|]+?) \| ([a-z]{2}) \|", text, re.MULTILINE)
    assert len(rows) == len(SUPPORTED_LANGUAGES)
    assert {code: name for name, code in rows} == SUPPORTED_LANGUAGES


def test_catalog_baseline_is_documented() -> None:
    catalog = ROOT / "catalog/ix-dev/community/odobot"
    version = (catalog / "app.yaml").read_text().split("app_version: ", 1)[1].splitlines()[0]
    assert f'tag: "{version}@sha256:' in (catalog / "ix_values.yaml").read_text()
    assert f"Pinned bot {version} " in (ROOT / "catalog/README.md").read_text()


def test_roadmap_and_changelog_follow_release() -> None:
    roadmap = (ROOT / "ROADMAP.md").read_text()
    assert f"**Released through [v{VERSION}]" in roadmap
    changelog = (ROOT / "CHANGELOG.md").read_text()
    assert re.findall(r"^## \[([0-9.]+)\] - ", changelog, re.MULTILINE)[0] == VERSION
