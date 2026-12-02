"""Run one tray-controlled companion process without a console window.

Output and exceptions go to a rotating log in LocalAppData. This process
waits for the HA switch; it does not need a Home Assistant user token.
"""

import logging
from logging.handlers import RotatingFileHandler
import os
from pathlib import Path
import sys


class _LogStream:
    def __init__(self, logger):
        self.logger = logger

    def write(self, text):
        for line in text.splitlines():
            if line:
                self.logger.info("%s", line)

    def flush(self):
        pass


def main():
    base = os.environ.get("LOCALAPPDATA")
    if not base:
        return
    directory = Path(base) / "AudioLightSync"
    directory.mkdir(parents=True, exist_ok=True)
    logger = logging.getLogger("audio_light_sync")
    logger.setLevel(logging.INFO)
    handler = RotatingFileHandler(directory / "companion.log",
                                  maxBytes=2_000_000, backupCount=2,
                                  encoding="utf-8")
    handler.setFormatter(logging.Formatter("%(asctime)s %(message)s"))
    logger.addHandler(handler)
    sys.stdout = _LogStream(logger)
    sys.stderr = _LogStream(logger)

    from live import main as run_companion
    logger.info("Starting Audio Light Sync companion")
    try:
        run_companion(["--control-stdin"])
    except Exception:
        logger.exception("Companion crashed")


if __name__ == "__main__":
    main()
