"""
Entry point: ``flatcam`` (console script) or ``python -m flatcam``.
"""

import argparse
import logging
import os
import sys
import traceback


def _install_excepthook(get_app):
    """
    PyQt6 aborts the whole process on an exception that escapes a slot,
    unless sys.excepthook is replaced. Log it and report it in the status
    bar instead, so one bug does not cost the user their session.
    """
    def hook(exc_type, exc, tb):
        if issubclass(exc_type, KeyboardInterrupt):
            sys.__excepthook__(exc_type, exc, tb)
            return
        text = "".join(traceback.format_exception(exc_type, exc, tb))
        logging.getLogger("base").error("Unhandled exception:\n%s", text)
        fc = get_app()
        if fc is not None:
            try:
                fc.inform.emit("[error] %s: %s (details in the terminal)" % (exc_type.__name__, exc))
            except Exception:
                pass

    sys.excepthook = hook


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

    holder = {}
    _install_excepthook(lambda: holder.get("app"))

    shellfile = os.path.abspath(args.shellfile) if args.shellfile else None
    fc = App(shellfile=shellfile)
    holder["app"] = fc  # also keeps a reference for the lifetime of the event loop
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
