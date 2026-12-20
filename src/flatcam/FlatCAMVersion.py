# ###########################################################
# FlatCAM: 2D Post-processing for Manufacturing            #
# http://flatcam.org                                       #
# Author: Juan Pablo Caram (c)                             #
# Date: 2/5/2014                                           #
# MIT Licence                                              #
# ###########################################################

# ################################################
#  FlatCAM - Version settings                   #
# ################################################

import logging
import os

version = {
    "number": 8.5,
    "date": (2016, 7, 1),  # Year, Month, Day
    "name": None,
    "release": False,
}


def debug_logging():
    return os.environ.get("FLATCAM_DEBUG", "") not in ("", "0")


def setup(app):
    app.version = version["number"]
    app.version_date = version["date"]
    # Verbose logs only on request (flatcam --debug): printing thousands of
    # debug lines while parsing a Gerber slows everything down.
    level = logging.DEBUG if debug_logging() else logging.WARNING
    for name in ('base', 'base2'):
        logging.getLogger(name).setLevel(level)

    if version["name"] is None and version["release"] is False:
        app.version_name = "Development Version"
    else:
        app.version_name = version["name"]
