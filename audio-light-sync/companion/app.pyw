"""Entry point for the packaged Windows companion."""

import sys
from pathlib import Path
import traceback


def main(argv=None):
    args = sys.argv[1:] if argv is None else argv
    if args == ["--worker"]:
        from startup import main as worker
        worker()
    elif args == ["--pair"]:
        from pair_gui import main as pair
        pair()
    elif len(args) == 2 and args[0] == "--self-check":
        import numpy  # noqa: F401
        import soundcard  # noqa: F401
        import pair_gui  # noqa: F401
        import startup  # noqa: F401
        import tray  # noqa: F401
        icon_dir = Path(__file__).with_name("icons")
        if not all((icon_dir / f"{name}.ico").is_file() for name in (
                "active", "error", "offline", "stopped", "waiting")):
            raise RuntimeError(f"Tray icons missing from {icon_dir}")
        Path(args[1]).write_text("Audio Light Sync bundle: OK\n", encoding="utf-8")
    elif args == [] or args == ["--start"]:
        from tray import Tray
        Tray().run()
    else:
        raise SystemExit("Unknown Audio Light Sync action")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        if "--self-check" in sys.argv:
            try:
                Path(sys.argv[-1]).write_text(traceback.format_exc(), encoding="utf-8")
            except OSError:
                pass
        raise
