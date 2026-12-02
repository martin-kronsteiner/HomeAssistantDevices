"""Prepare the installable one-integration repository from this source tree."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import shutil


PROJECT = Path(__file__).resolve().parents[1]
SOURCE = PROJECT / "custom_components" / "audio_light_sync"


def build(destination: Path) -> Path:
    manifest = json.loads((SOURCE / "manifest.json").read_text(encoding="utf-8"))
    if manifest.get("domain") != "audio_light_sync":
        raise ValueError("Wrong integration domain")
    component = destination / "custom_components" / "audio_light_sync"
    if destination.exists():
        shutil.rmtree(destination)
    component.mkdir(parents=True)
    for source in sorted(SOURCE.rglob("*")):
        if source.is_symlink():
            raise ValueError(f"Symlink in integration: {source}")
        if not source.is_file() or "__pycache__" in source.parts or source.suffix == ".pyc":
            continue
        relative = source.relative_to(SOURCE)
        if any(part.startswith(".") for part in relative.parts):
            continue
        target = component / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
    shutil.copyfile(PROJECT / "docs" / "marketplace-readme.de.md", destination / "README.md")
    (destination / "docs").mkdir()
    shutil.copyfile(PROJECT / "docs" / "controls.de.md", destination / "docs" / "controls.de.md")
    (destination / "hacs.json").write_text(json.dumps({
        "name": "Audio Light Sync",
        "homeassistant": "2026.11.0",
    }, indent=2) + "\n", encoding="utf-8")
    return destination


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=PROJECT / "dist" / "marketplace-repository")
    args = parser.parse_args()
    print(build(args.output))
