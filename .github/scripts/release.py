#!/usr/bin/env python3
"""Release steps, so that a version is written in one place: the release itself.

    release.py prepare 0.4.0   write the version into the manifest and give the
                               changelog's "Unreleased" section that heading
    release.py notes 0.4.0     print that version's release notes

Run by .github/workflows/release.yml. Both work on the repository this file is
in, or on the one given with --root.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

MANIFEST = "custom_components/entity_fallback/manifest.json"
CHANGELOG = "CHANGELOG.md"
HACS = "hacs.json"
UNRELEASED = "Unreleased"

_VERSION = re.compile(r"\d+\.\d+\.\d+")


class ReleaseError(Exception):
    """The release cannot be made as asked."""


def _key(version: str) -> tuple[int, ...]:
    return tuple(int(part) for part in version.split("."))


def sections(changelog: str) -> dict[str, str]:
    """Return the body of every `## heading` of the changelog, in order."""
    found: dict[str, str] = {}
    parts = re.split(r"^## +(.+?) *$", changelog, flags=re.MULTILINE)
    for heading, body in zip(parts[1::2], parts[2::2], strict=True):
        found[heading] = body.strip()
    return found


def minimum_home_assistant(root: Path) -> str:
    """Return the oldest supported Home Assistant as "YYYY.M", from hacs.json."""
    version: str = json.loads((root / HACS).read_text())["homeassistant"]
    return ".".join(version.split(".")[:2])


def prepare(root: Path, version: str) -> None:
    """Turn what is unreleased into the given version."""
    if not _VERSION.fullmatch(version):
        raise ReleaseError(f"{version!r} is not a version like 1.2.3")
    manifest_path = root / MANIFEST
    manifest = json.loads(manifest_path.read_text())
    current: str = manifest["version"]
    if _key(version) <= _key(current):
        raise ReleaseError(f"{version} is not newer than the current {current}")

    changelog_path = root / CHANGELOG
    changelog = changelog_path.read_text()
    found = sections(changelog)
    if version in found:
        raise ReleaseError(f"The changelog already has a section for {version}")
    if not found.get(UNRELEASED):
        raise ReleaseError(
            f'The changelog has nothing under "## {UNRELEASED}" to release'
        )

    manifest["version"] = version
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n")
    changelog_path.write_text(
        re.sub(
            rf"^## +{UNRELEASED} *$",
            f"## {version}",
            changelog,
            count=1,
            flags=re.MULTILINE,
        )
    )


def notes(root: Path, version: str) -> str:
    """Return the release notes of a version: its changelog section.

    The changelog links to files of the repository. A release page is not in
    the repository, so those links are pointed at the files as of the tag.
    """
    found = sections((root / CHANGELOG).read_text())
    if not found.get(version):
        raise ReleaseError(f"The changelog has no section for {version}")
    repository: str = json.loads((root / MANIFEST).read_text())["documentation"]
    body = re.sub(
        r"\]\((?![a-z]+:|#|/)([^)]+)\)",
        rf"]({repository}/blob/v{version}/\1)",
        found[version],
    )
    return (
        f"{body}\n\nRequires Home Assistant {minimum_home_assistant(root)} or newer.\n"
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("command", choices=["prepare", "notes"])
    parser.add_argument("version")
    parser.add_argument(
        "--root", type=Path, default=Path(__file__).resolve().parents[2]
    )
    args = parser.parse_args()
    try:
        if args.command == "prepare":
            prepare(args.root, args.version)
        else:
            sys.stdout.write(notes(args.root, args.version))
    except ReleaseError as err:
        print(f"error: {err}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
