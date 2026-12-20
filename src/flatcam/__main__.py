"""
Entry point: ``flatcam`` (console script) or ``python -m flatcam``.
"""

import argparse
import os
import sys


def main(argv=None):
    parser = argparse.ArgumentParser(prog="flatcam", description="FlatCAM: 2D computer-aided PCB manufacturing")
    parser.add_argument("--shellfile", metavar="FILE",
                        help="Tcl script to run in the FlatCAM shell after start-up")
    parser.add_argument("--debug", action="store_true",
                        help="verbose debug logging (same as FLATCAM_DEBUG=1)")
    args, qt_args = parser.parse_known_args(argv if argv is not None else sys.argv[1:])
    if args.debug:
        os.environ["FLATCAM_DEBUG"] = "1"

    from PyQt6 import QtCore, QtWidgets

    app = QtWidgets.QApplication([sys.argv[0], *qt_args])
    app.setApplicationName("FlatCAM")
    # FlatCAM's icons and plot canvas are designed for a light theme: keep it
    # light even when the OS (e.g. macOS dark mode) asks for dark.
    hints = app.styleHints()
    if hasattr(hints, "setColorScheme"):  # Qt >= 6.8
        hints.setColorScheme(QtCore.Qt.ColorScheme.Light)
    app.setOrganizationName("FlatCAM")
    QtCore.QDir.setSearchPaths("share", [os.path.join(os.path.dirname(os.path.abspath(__file__)), "share")])

    from flatcam.FlatCAMApp import App

    shellfile = os.path.abspath(args.shellfile) if args.shellfile else None
    fc = App(shellfile=shellfile)  # noqa: F841 - keep a reference for the lifetime of the event loop
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
