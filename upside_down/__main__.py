"""Allow running with: python -m upside_down [cli|server]"""

import sys


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "cli"

    if mode == "server":
        from .server import run
    else:
        from .cli import run

    run()


main()
