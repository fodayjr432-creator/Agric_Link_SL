"""AgriLink SL terminal application entry point."""

import os
import sys

# Ensure the prototype package is importable when run directly.
_PROTOTYPE_DIR = os.path.dirname(os.path.abspath(__file__))
if _PROTOTYPE_DIR not in sys.path:
    sys.path.insert(0, _PROTOTYPE_DIR)

from ui.main_menu import AgriLinkApp


def main():
    app = AgriLinkApp()
    app.run()


if __name__ == "__main__":
    main()
