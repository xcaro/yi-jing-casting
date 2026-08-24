#!/usr/bin/env python3
"""Production launcher; implementation lives in ``yi_jing.interfaces.cli``."""

import sys


try:
    from yi_jing.interfaces.cli import main
except ModuleNotFoundError as error:
    if error.name != "swisseph":
        raise

    print("Chưa cài package cần thiết.", file=sys.stderr)
    sys.exit(1)


if __name__ == "__main__":
    main()
