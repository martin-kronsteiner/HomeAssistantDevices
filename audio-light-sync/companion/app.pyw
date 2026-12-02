"""Entry point for the packaged Windows companion."""

import sys
from pathlib import Path

from pair_gui import main as pair
from startup import main as worker
from tray import Tray


def main(argv=None):
    args = sys.argv[1:] if argv is None else argv
    if args == ["--worker"]:
        worker()
    elif args == ["--pair"]:
        pair()
    elif args == ["--self-check"]:
        import numpy  # noqa: F401
        import soundcard  # noqa: F401
        icon_dir = Path(__file__).with_name("icons")
        if not all((icon_dir / f"{name}.ico").is_file() for name in (
                "active", "error", "offline", "stopped", "waiting")):
            raise SystemExit(2)
    elif args == [] or args == ["--start"]:
        Tray().run()
    else:
        raise SystemExit("Unknown Audio Light Sync action")


if __name__ == "__main__":
    main()
