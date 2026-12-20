"""Switching units in the Application defaults form converts the default lengths."""
import sys

import pytest
from PyQt6 import QtWidgets

from flatcam.FlatCAMApp import App


@pytest.fixture(scope="module")
def fc():
    app = QtWidgets.QApplication.instance() or QtWidgets.QApplication(sys.argv[:1])
    fcapp = App(user_defaults=False)
    yield fcapp
    app.processEvents()


def test_defaults_units_toggle_scales_lengths(fc):
    assert fc.defaults["units"] == "MM"
    before = {k: fc.defaults[k] for k in App.UNIT_DIMENSIONS}

    fc.defaults_form.units_radio.set_value("IN")
    assert fc.defaults["units"] == "IN"
    assert fc.defaults["gerber_isotooldia"] == pytest.approx(0.4 / 25.4)
    assert fc.defaults_form.gerber_group.iso_tool_dia_entry.get_value() == pytest.approx(0.4 / 25.4)

    fc.defaults_form.units_radio.set_value("MM")
    assert fc.defaults["units"] == "MM"
    for k, v in before.items():
        assert fc.defaults[k] == pytest.approx(v), k
    # Not a length: unchanged.
    assert fc.defaults["geometry_paintoverlap"] == pytest.approx(0.15)
