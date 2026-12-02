"""Entry point for the packaged Windows companion."""

import sys

from pair_gui import main as pair
from startup import main as worker
from tray import Tray


def main(argv=None):
    args = sys.argv[1:] if argv is None else argv
    if args == ["--worker"]:
        worker()
    elif args == ["--pair"]:
        pair()
    elif args == [] or args == ["--start"]:
        Tray().run()
    else:
        raise SystemExit("Unknown Audio Light Sync action")


if __name__ == "__main__":
    main()
