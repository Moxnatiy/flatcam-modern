FlatCAM (modern port)
=====================

[English](README.md) | Українська


FlatCAM 8.5 (c) 2014-2016 Juan Pablo Caram, MIT License.
Переведено на сучасний стек: Python 3.11+, PyQt6, Shapely 2, NumPy 2, Matplotlib 3.8+.

FlatCAM готує CNC-завдання для виготовлення друкованих плат: бере Gerber/Excellon
з вашої САПР і генерує G-code для isolation routing, свердління, вирізання контуру.
Цей форк перевірено як «плотер»: маркер на голові 3D-принтера малює резист на
текстоліті (Z вниз — малює, Z вгору — переїзд).


Встановлення
------------

Потрібен Python 3.11 або новіший. Усі залежності ставляться з pip (готові wheel-и для
macOS Apple Silicon/Intel, Linux, Windows).

З `uv` (рекомендовано: Python від uv має Tk, тож працює Tcl-консоль):

```bash
cd flatcam-modern
uv venv --python 3.12
uv pip install .
.venv/bin/flatcam          # Windows: .venv\Scripts\flatcam
```

Або зі стандартними `venv` + `pip`:

```bash
python3 -m venv .venv
.venv/bin/pip install .
.venv/bin/flatcam
```

Також можна запускати як `python -m flatcam`. Опція `--shellfile script.tcl` виконує
Tcl-скрипт після старту.

Для розробки: `pip install -e '.[test]'`, тести: `pytest` (GUI-тести самі вмикають
`QT_QPA_PLATFORM=offscreen` і не чіпають ваші налаштування).

Примітки до платформ:

* **Tcl-консоль** (меню Tool → Command Line, скрипти `--shellfile`) потребує `tkinter`.
  Якщо його немає (наприклад, Homebrew Python без `python-tk`), застосунок працює,
  лише консоль показує повідомлення, що вона недоступна. Python від uv, python.org і
  Windows-інсталятор мають Tk; на Debian/Ubuntu: `sudo apt install python3-tk`.
* **Linux**: Qt 6 потрібна `libxcb-cursor0` (`sudo apt install libxcb-cursor0`).
* Налаштування користувача: `~/.FlatCAM` (macOS/Linux), `%APPDATA%\FlatCAM` (Windows).


Gerber → G-code для маркера на 3D-принтері
------------------------------------------

1. Вкладка **Options → Units: mm** до відкриття файлів. Klipper не знає `G20` (дюйми) і
   сприйме координати як міліметри; Marlin підтримує `G20` лише з `INCH_MODE_SUPPORT`.
2. **File → Open Gerber** (шар міді), за потреби **Open Excellon** (отвори).
3. Вкладка **Selected** для Gerber: **Tool dia** = ширина лінії маркера (наприклад
   0.4–0.5 мм), **Width (# passes)** = скільки контурів малювати (більше = ширший проміжок між
   доріжками), **Generate Geometry**.
4. Для об'єкта `*_iso`: **Cut Z** = висота, де маркер торкається плати, **Travel Z** =
   на 1–2 мм вище, **Feed Rate** у мм/хв (наприклад 1200), **Generate**.
   Z абсолютні, у координатах принтера.
5. Для об'єкта `*_iso_cnc`: у **Prepend to G-Code** додайте, наприклад, `G28` (хомінг)
   і `G90`, у **Append to G-Code** підйом: `G0 Z10`. Далі **Export G-Code**.

Що є в G-code: `G21 G90 G94`, `G00 Z<travel>` (маркер угору), `G01 Z<cut>`
(маркер униз), `G01 X.. Y..` (малювання), наприкінці `G00 X0Y0`. Також є
`M03`/`M05` (шпиндель) і `G94`. Klipper і Marlin без шпинделя пропускають їх із
попередженням «Unknown command». Якщо попередження заважають, видаліть ці рядки
вручну (поле Postprocessing-Script в оригінальному FlatCAM 8.5 нічого не робить).
На Klipper і Marlin `G0` рухається з останньою заданою F, тобто переїзди йдуть зі
швидкістю малювання.

Зміщення плати на столі задається інструментом **Offset** об'єкта або через
`G92` у Prepend to G-Code. Для нижнього шару є **Tool → Double-Sided PCB Tool** (дзеркалення).


Що змінено відносно оригіналу
-----------------------------

База: гілка `old_flatcam_pyqt5` (FlatCAM 8.5 вже на Python 3 + PyQt5, 2020–2023).
Вона новіша за `master` (PyQt4). Гілку `Beta` (8.99x) не взято: вона в рази більша і
тягне VisPy/OpenGL, GDAL, rasterio, ortools, тому портувати й ставити її значно важче.

* **PyQt5 → PyQt6**: повністю кваліфіковані enum-и (`Qt.AlignmentFlag.AlignLeft`
  тощо), `QAction` перенесено в `QtGui`, `exec_()` → `exec()`, `checkState()`/
  `setCheckState()` через enum, бекенд matplotlib `qtagg`, моноширинний системний
  шрифт у консолі, світла колірна схема примусово (іконки й канва розраховані на неї;
  інакше в темній темі macOS чорні іконки не видно).
* **Shapely 1.x → 2.x**: multi-геометрії більше не ітеруються. Для цього є хелпер
  `geoms_of()`, а `autolist()` виправлено (без цього ізоляція мовчки губила частину
  контурів). Геометрії незмінні, тому `geom.coords = ...` замінено створенням нових
  об'єктів (з'єднання шляхів, реверс шляхів у CNC-генераторі). `MultiPolygon` з
  вкладених мультиполігонів розгортається.
* Пакет **descartes** (не підтримується, ламається з Shapely 2) замінено власним
  `flatcam/polygonpatch.py`.
* **NumPy 2**: `numpy.Inf` → `numpy.inf`.
* **svg.path 6/7**: `Path.closed` прибрали в бібліотеці. Імпорт SVG тепер розбиває
  шлях на підшляхи (`Move`/`Close`), а дірки рахує за правилом even-odd.
* `simplejson` → стандартний `json`. Прибрано `scipy` (не використовувався) і
  `pywin32` (шлях `%APPDATA%` береться зі змінної середовища).
* **Пакування**: код у `src/flatcam/`, `pyproject.toml`, точка входу `flatcam` /
  `python -m flatcam`. Іконки встановлюються як package data і шукаються через Qt
  search path `share:`, тож `os.chdir` у теку програми більше не потрібен. Аргументи
  командного рядка розбираються в `main()`, а не під час імпорту класу `App`.
* `tkinter` став необов'язковим (див. вище).
* Заводські налаштування метричні (мм), бо KiCad і прошивки принтерів працюють у мм.
  Збережені налаштування в `~/.FlatCAM` мають пріоритет: якщо там дюйми, перемкніть
  одиниці в *Options*.
* Консоль за замовчуванням тиха; `flatcam --debug` (або `FLATCAM_DEBUG=1`) вмикає
  детальний лог. Атрибути Gerber X2 (`%TF/%TA/%TO/%TD`, які пише KiCad) більше не
  показуються як проігноровані рядки.
* **Швидкодія канви**: кожен об'єкт малюється одним артистом matplotlib (один
  складений патч або одна `LineCollection`), а не окремим артистом на кожен
  полігон чи шлях. Патчі додаються без повільного перерахунку меж даних по кожному
  сегменту. Прев'ю CNC об'єднує шляхи за типом і не показує номери шляхів, якщо їх
  більше 100. Під час pan і zoom колесом канва малює трансформований знімок
  останнього рендера, а повністю перемальовує після закінчення жесту. Виміряно на
  реальній платі на Retina Mac: Gerber 0.5 с → 0.03 с, CNC 0.58 с → 0.1 с, один
  крок pan/zoom ~100 мс → 4–8 мс.
* Вимкнено автоматичну перевірку версії й відправку статистики на flatcam.org (сервіс
  не працює).
* Виправлено помилки: у `path_connect` гілка «right» брала `left.coords`; невалідні
  escape-послідовності в regex (SyntaxWarning у Python 3.12+); неправильні виклики
  `log.warning(fmt, arg)`; скасування діалогів Export G-Code / Save Project As
  призводило до помилки; від'ємний розмір поля вводу консолі.
* Видалено застарілі `setup.py`, `requirements.txt`, `make_win32.py`, `FlatCAM.spec`,
  `setup_ubuntu.sh`, `upgrade_geos.sh`, `sandbox/`, `bugs/`. Історія лишилась у git.
* Тести переведено на pytest (`tests/conftest.py`). Додано
  `tests/test_isolation_gcode.py`: Gerber → isolation → G-code у мм на реальній
  платі, з перевіркою, що довжина траєкторії пера дорівнює контуру ізоляції.

Перевірено на macOS (Apple Silicon), Python 3.11 і 3.12: усі тести проходять, GUI
запускається з чистого venv, ланцюжок Gerber/Excellon → isolation → CNCJob →
експорт G-code працює і через GUI, і через Tcl-консоль. На Linux і Windows не
запускалось, але платформних хаків у коді не лишилось.
