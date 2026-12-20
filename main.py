"""Entry point for System Manager.

Starts the PySide6 application and kicks off the background collector thread.
"""

import sys
from system_manager.ui import run_app


def main():
    run_app()


if __name__ == "__main__":
    main()
