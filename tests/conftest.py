import os
import tempfile

import matplotlib

# Keep matplotlib's real config/font cache (rebuilding it takes ~25 s).
os.environ.setdefault("MPLCONFIGDIR", matplotlib.get_configdir())

# Run Qt without a display and keep the user's real FlatCAM settings untouched.
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
_home = tempfile.mkdtemp(prefix="flatcam-test-home-")
os.environ["HOME"] = _home
os.environ["APPDATA"] = _home

collect_ignore = ["other", "canvas", "gerber_parsing_profiling", "toolpath_optimization_profiling"]


def pytest_pycollect_makeitem(collector, name, obj):
    # tests/test_tclCommands/* hold helper functions (test_xxx(self, ...)) that
    # test_tcl_shell.py imports and calls from its TestCase; they are not
    # standalone tests.
    module = getattr(obj, "__module__", "") or ""
    if callable(obj) and "test_tclCommands" in module and not isinstance(obj, type):
        return []
    return None
