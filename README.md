FlatCAM (modern port)
=====================

English | [Українська](README.uk.md)

FlatCAM 8.5 (c) 2014-2016 Juan Pablo Caram, MIT License.
Ported to a current stack: Python 3.11+, PyQt6, Shapely 2, NumPy 2, Matplotlib 3.8+.

FlatCAM prepares CNC jobs for making PCBs: it takes Gerber/Excellon files from your
PCB CAD program and generates G-code for isolation routing, drilling and board cutout.
This fork has been tested as a "plotter" setup: a marker on a 3D printer head draws
etch resist onto copper-clad board (Z down = draw, Z up = travel).


Installation
------------

Requires Python 3.11 or newer. All dependencies install from pip (prebuilt wheels for
macOS Apple Silicon/Intel, Linux and Windows).

With `uv` (recommended: uv-managed Python ships Tk, so the Tcl console works):

```bash
git clone https://github.com/Moxnatiy/flatcam-modern.git
cd flatcam-modern
uv venv --python 3.12
uv pip install .
.venv/bin/flatcam          # Windows: .venv\Scripts\flatcam
```

Or with plain `venv` + `pip`:

```bash
python3 -m venv .venv
.venv/bin/pip install .
.venv/bin/flatcam
```

You can also run it as `python -m flatcam`. `--shellfile script.tcl` runs a Tcl script
after start-up.

Development: `pip install -e '.[test]'`, then `pytest`. GUI tests switch to
`QT_QPA_PLATFORM=offscreen` themselves and do not touch your settings.

Platform notes:

* The **Tcl console** (Tool → Command Line, `--shellfile` scripts) needs `tkinter`.
  Without it (e.g. Homebrew Python without `python-tk`) the app still works and the
  console just reports that it is unavailable. uv-managed Python, python.org builds and
  the Windows installer include Tk; on Debian/Ubuntu run `sudo apt install python3-tk`.
* **Linux**: Qt 6 needs `libxcb-cursor0` (`sudo apt install libxcb-cursor0`).
* User settings: `~/.FlatCAM` (macOS/Linux), `%APPDATA%\FlatCAM` (Windows).


Gerber → G-code for a marker on a 3D printer
--------------------------------------------

1. In the **Options** tab set **Units: mm** before opening files. Klipper does not
   support `G20` (inches) and will read the coordinates as millimetres; Marlin only
   supports `G20` with `INCH_MODE_SUPPORT`.
2. **File → Open Gerber** (copper layer), and **Open Excellon** (holes) if needed.
3. In the **Selected** tab for the Gerber object: **Tool dia** = marker line width
   (e.g. 0.4–0.5 mm), **Width (# passes)** = how many outlines to draw (more = wider
   gap between traces), then **Generate Geometry**.
4. For the `*_iso` object: **Cut Z** = the height where the marker touches the board,
   **Travel Z** = 1–2 mm higher, **Feed Rate** in mm/min (e.g. 1200), then **Generate**.
   Z values are absolute, in printer coordinates.
5. For the `*_iso_cnc` object: put e.g. `G28` (home) and `G90` into
   **Prepend to G-Code**, a lift such as `G0 Z10` into **Append to G-Code**, then
   **Export G-Code**.

The G-code contains `G21 G90 G94`, `G00 Z<travel>` (marker up), `G01 Z<cut>`
(marker down), `G01 X.. Y..` (drawing), and ends with `G00 X0Y0`. It also contains
`M03`/`M05` (spindle) and `G94`; Klipper and Marlin without a spindle usually skip them
with an "Unknown command" warning. Remove those lines by hand if needed (the
Postprocessing-Script field is a no-op in the original FlatCAM 8.5).
On Klipper and Marlin `G0` uses the last F value, so travel moves run at the drawing
feed rate.

Position the board on the bed with the object's **Offset** tool or a `G92` in
Prepend to G-Code. For the bottom layer use **Tool → Double-Sided PCB Tool** (mirroring).


Changes from the original
-------------------------

Base: the `old_flatcam_pyqt5` branch of https://bitbucket.org/jpcgt/flatcam (FlatCAM
8.5 already on Python 3 + PyQt5, 2020–2023). It is newer than `master` (PyQt4). The
`Beta` branch (8.99x) was not used: it is several times larger and depends on
VisPy/OpenGL, GDAL, rasterio and ortools, which are much harder to port and install.

* **PyQt5 → PyQt6**: fully scoped enums (`Qt.AlignmentFlag.AlignLeft`, ...),
  `QAction` moved to `QtGui`, `exec_()` → `exec()`, check states via enums,
  matplotlib `qtagg` backend, system monospace font in the console, forced light colour
  scheme (icons and canvas are designed for it; in macOS dark mode the black toolbar
  icons were invisible).
* **Shapely 1.x → 2.x**: multi-part geometries are no longer iterable. A
  `geoms_of()` helper handles that and `autolist()` was fixed (without this, isolation
  silently lost part of the outlines). Geometries are immutable, so `geom.coords = ...`
  became construction of new objects (path joining, path reversal in the CNC
  generator). `MultiPolygon` built from nested multipolygons is flattened.
* The unmaintained **descartes** package (broken with Shapely 2) is replaced by
  `flatcam/polygonpatch.py`.
* **NumPy 2**: `numpy.Inf` → `numpy.inf`.
* **svg.path 6/7**: the library dropped `Path.closed`. SVG import now splits paths
  into sub-paths (`Move`/`Close`) and computes holes with the even-odd rule.
* `simplejson` → standard `json`. Removed `scipy` (unused) and `pywin32`
  (`%APPDATA%` is read from the environment).
* **Packaging**: code lives in `src/flatcam/`, `pyproject.toml`, entry point `flatcam`
  / `python -m flatcam`. Icons are installed as package data and found via the Qt
  `share:` search path, so the app no longer `chdir`s into its own folder. Command-line
  arguments are parsed in `main()` rather than when the `App` class is imported.
* `tkinter` is optional (see above).
* Factory defaults are metric (mm), since KiCad and printer firmware use mm. Saved
  settings in `~/.FlatCAM` still win: switch units in *Options* if yours are inch.
* Quiet console by default; `flatcam --debug` (or `FLATCAM_DEBUG=1`) restores the
  verbose log. Gerber X2 attributes (`%TF/%TA/%TO/%TD`, written by KiCad) are no
  longer reported as ignored lines.
* **Canvas performance**: every object is drawn as a single matplotlib artist
  (one compound patch or one `LineCollection`) instead of one artist per
  polygon/path; patches are added without matplotlib's per-segment data-limit
  scan; CNC previews union the tool paths per kind and skip path numbers on jobs
  with more than 100 paths. Panning and wheel zoom paint a transformed snapshot of
  the last render and re-render once the gesture ends, instead of re-rendering on
  every mouse event. Measured on a real board on a Retina Mac: Gerber plot
  0.5 s → 0.03 s, CNC plot 0.58 s → 0.1 s, a pan/zoom step ~100 ms → 4–8 ms.
* Disabled the automatic version check and usage statistics upload to flatcam.org
  (the service is gone).
* Bug fixes: `path_connect` used `left.coords` in the "right" branch; invalid escape
  sequences in regexes (SyntaxWarning on Python 3.12+); wrong `log.warning(fmt, arg)`
  calls; cancelling the Export G-Code / Save Project As dialogs raised an error;
  negative size of the console input field.
* Removed obsolete `setup.py`, `requirements.txt`, `make_win32.py`, `FlatCAM.spec`,
  `setup_ubuntu.sh`, `upgrade_geos.sh`, `sandbox/`, `bugs/` (still in git history).
* Tests run under pytest (`tests/conftest.py`). Added `tests/test_isolation_gcode.py`:
  Gerber → isolation → G-code in mm on a real board, checking that the pen-down path
  length equals the isolation outline.

Tested on macOS (Apple Silicon) with Python 3.11 and 3.12: all tests pass, the GUI
starts from a clean venv, and the Gerber/Excellon → isolation → CNCJob → G-code export
chain works both from the GUI and from the Tcl console. Not yet run on Linux or Windows,
but no platform-specific hacks remain in the code.
