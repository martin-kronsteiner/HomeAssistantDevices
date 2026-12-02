"""Build a single-file, offline Home Assistant installer from the integration."""

from __future__ import annotations

import argparse
import base64
import gzip
import hashlib
import io
import json
import tarfile
from pathlib import Path


PROJECT = Path(__file__).resolve().parents[1]
COMPONENT = PROJECT / "custom_components" / "audio_light_sync"


def archive_component() -> bytes:
    payload = io.BytesIO()
    with gzip.GzipFile(fileobj=payload, mode="wb", mtime=0) as compressed:
        with tarfile.open(fileobj=compressed, mode="w") as archive:
            for path in sorted(COMPONENT.rglob("*")):
                if path.is_symlink():
                    raise ValueError(f"Refusing a symlink: {path}")
                if not path.is_file() or "__pycache__" in path.parts or path.suffix == ".pyc":
                    continue
                relative = path.relative_to(COMPONENT)
                if any(part.startswith(".") for part in relative.parts):
                    continue
                content = path.read_bytes()
                info = tarfile.TarInfo(f"audio_light_sync/{relative.as_posix()}")
                info.size = len(content)
                info.mode = 0o644
                info.mtime = 0
                archive.addfile(info, io.BytesIO(content))
    return payload.getvalue()


def build(output: Path) -> Path:
    manifest = json.loads((COMPONENT / "manifest.json").read_text(encoding="utf-8"))
    if manifest.get("domain") != "audio_light_sync":
        raise ValueError("Unexpected integration domain")
    version = manifest["version"]
    payload = archive_component()
    checksum = hashlib.sha256(payload).hexdigest()
    script = f'''#!/bin/sh
# Audio Light Sync {version}: offline Home Assistant installer.
# Generated from the project sources; do not edit the encoded payload.
set -eu

config_dir=${{ALS_CONFIG_DIR:-/config}}
if [ ! -d "$config_dir" ]; then
    echo "Home Assistant config directory not found: $config_dir" >&2
    exit 1
fi
for utility in sed base64 sha256sum tar mktemp grep; do
    if ! command -v "$utility" >/dev/null 2>&1; then
        echo "Required utility missing: $utility" >&2
        exit 1
    fi
done

stage=$(mktemp -d "$config_dir/.audio_light_sync-install.XXXXXX")
finish() {{
    status=$?
    if [ "$status" -ne 0 ] && [ -n "${{backup:-}}" ] && [ ! -e "${{target:-}}" ]; then
        mv "$backup" "$target" || echo "Restore the backup manually: $backup" >&2
    fi
    rm -rf "$stage"
}}
trap finish 0
trap 'exit 1' 1 2 3 15
sed '1,/^__AUDIO_LIGHT_SYNC_PAYLOAD__$/d' "$0" | base64 -d > "$stage/package.tar.gz"
actual=$(sha256sum "$stage/package.tar.gz")
actual=${{actual%% *}}
if [ "$actual" != "{checksum}" ]; then
    echo "Package checksum mismatch; nothing was installed." >&2
    exit 1
fi
tar -xzf "$stage/package.tar.gz" -C "$stage"
source_dir="$stage/audio_light_sync"
if [ ! -f "$source_dir/manifest.json" ] || [ ! -f "$source_dir/__init__.py" ]; then
    echo "Incomplete integration package; nothing was installed." >&2
    exit 1
fi
if ! grep -Eq '"domain"[[:space:]]*:[[:space:]]*"audio_light_sync"' "$source_dir/manifest.json"; then
    echo "Wrong integration domain; nothing was installed." >&2
    exit 1
fi

components="$config_dir/custom_components"
target="$components/audio_light_sync"
backup_root="$config_dir/audio_light_sync_backups"
mkdir -p "$components"
backup=''
if [ -e "$target" ] || [ -L "$target" ]; then
    mkdir -p "$backup_root"
    backup=$(mktemp -d "$backup_root/audio_light_sync-$(date +%Y%m%d-%H%M%S).XXXXXX")
    rmdir "$backup"
    mv "$target" "$backup"
fi
if ! mv "$source_dir" "$target"; then
    echo "Installation failed; restoring previous version." >&2
    exit 1
fi
echo "Audio Light Sync {version} installed in $target"
if [ -n "$backup" ]; then
    echo "Previous version saved in $backup"
fi
echo "Restart Home Assistant: Settings > System > power icon > Restart Home Assistant."
exit 0
__AUDIO_LIGHT_SYNC_PAYLOAD__
'''
    encoded = base64.b64encode(payload).decode("ascii")
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", encoding="ascii", newline="\n") as installer:
        installer.write(script + "\n".join(encoded[i : i + 76] for i in range(0, len(encoded), 76)) + "\n")
    return output


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="Installer path (default: dist/audio-light-sync-ha-VERSION-install.sh)")
    args = parser.parse_args()
    manifest = json.loads((COMPONENT / "manifest.json").read_text(encoding="utf-8"))
    output = args.output or PROJECT / "dist" / f"audio-light-sync-ha-{manifest['version']}-install.sh"
    print(build(output))


if __name__ == "__main__":
    main()
