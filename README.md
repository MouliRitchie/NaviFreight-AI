# NaviFreight AI V4.2 — streamlined hybrid release
Source-based academic decision support for India's 12 major ports. The V3.0 visual system, logo, animation and settings are retained. This build removes the synthetic data mode and legacy synthetic datasets. Trained targets are weekly dry-bulk port calls and aggregate import volume across 11 selected port groups. No trained freight-price or individual waiting-time model is included.

## Windows quick start
1. Extract the entire ZIP into a new folder. Keep the directory structure intact.
2. Install Python 3.11 or 3.12 (64-bit), with the Python launcher/PATH enabled.
3. Double-click `START_WINDOWS.bat`. First run installs pinned Python packages; allow internet access to pip. Open http://127.0.0.1:8765 if the browser does not open. Keep the terminal open. Ctrl+C stops the server.
4. For training, stop the server and double-click `TRAIN_MODELS.bat`. It regenerates cleaned traffic, saved models, metrics, test predictions, plots and a log. Run the starter again to see the updated results.
5. To run cells individually, use `OPEN_NOTEBOOK.bat` after initial setup. In Jupyter select Run All or execute sequentially. The included notebook already contains actual executed outputs. The notebook also runs hybrid_training.py and rewrites the same output files; back up before retraining.
6. For a complete new PortWatch export, use `UPDATE_TRAFFIC_WINDOWS.bat` and supply the full CSV path without quotes. Keep the updated original and replace `datasets/raw/india-daily-port-activity-data-and-shipment-estimates.csv` if you want future normal runs to use it. Back up first.

## Read these first
- `documentation/SETUP_GUIDE.pdf` — installation, execution, troubleshooting and retraining.
- `documentation/PROJECT_DEVELOPMENT.pdf` — end-to-end methodology, current implementation, evaluation, limitations.
- `documentation/CODE_EXPLANATION.pdf` — per-file purpose, BAT semantics, API and calculations.
- `documentation/TRAINING_GUIDE.pdf` — reproducible notebook, algorithm, metrics, graph evidence.
- `documentation/DATASET_SOURCES.pdf` — source inventory, date/coverage and exclusions.
- `results/` and `graphs/` — actual held-out predictions, metrics, training logs, plots.
- `screenshots/` — real interface rendered through an in-memory handler harness; normal localhost browser transport was blocked by the build environment. These are not screenshots from your Windows machine.

## Linux/manual run
From the project root: `python -m venv .venv`, activate it, `python -m pip install -r requirements.txt`, `python app.py --no-browser`. Use `python run_training.py` to retrain and `python -m unittest -v test_project` for tests. The build used Python 3.13.5; Windows 3.11/3.12 are recommended but not tested here. Optional Jupyter dependencies installed by OPEN_NOTEBOOK.bat. No paid AI API required. Network calls to Open-Meteo and Frankfurter are optional; they may fail. If port 8765 is busy use `python app.py --port 8766` and open the corresponding URL.

## Current limitations
Port traffic and aggregate import activity have genuine training evidence. Neither is a freight price or waiting-time model. Four rate assessments are dated reference prices, not freight forecasts. Vessel screening uses user-confirmed inputs; historical berth quay length is not max LOA. No live charter availability, berth queue, or validated waiting-time model. Cost ranking is mathematical, not market prediction. Help & Support has been removed; no personal ticket data is collected. Historical source licensing/permission must be verified before public distribution. Project development guide reconstructs the earlier iterations from V3.0 and available inputs; it does not pretend to be a contemporaneous log of every previous coding session. Acknowledge AI assistance under your college policy.

## V4.0 training foundation
- Import activity outlook and 1–4-week rolling-origin evaluation; 30 source-derived graphs.
- Voyage cost calculation from confirmed inputs, DWT class and extra-wait sensitivity.
- UNCTAD broad DWT categories replace unsupported dimensions. Optimizer checks stated cargo capacity.
- Read documentation/TECH_STACK.pdf and documentation/PROJECT_DEVELOPMENT.pdf.
- GitHub: .gitignore deliberately excludes data, model artefacts, executed notebooks and derived material until reuse permissions are reviewed. A code-only clone is not runnable without separately authorized data/runtime artefacts. Do not force-add private or restricted data.
- Revised local academic scope is implemented, but Windows acceptance, guide approval, source reuse permissions, live external APIs and cloud hosting remain pending.

## V4.1 changes
- Unified route selection and voyage estimator: no rate-lookup dead end. Optional matching historical assessments are shown separately. Enter real commercial inputs or documented assumptions; no sample values are prefilled.
- Port activity & delay planning: lower/typical/elevated relative call volume, lowest predicted activity week, historical pre-berthing benchmark and extra-delay cost calculator. No calibrated queue or waiting-time model.
- Corrected chart axes, keyboard/hover points, date labels, forecast divider and descriptive historical error band (10th–90th percentiles of held-out actual minus prediction errors, added to forecast and clipped at zero). Not a calibrated prediction interval.
- Help & Support removed from navigation, server and diagrams; no SQLite runtime. Settings, branding and intro retained.
- Training data, fitted models, 30 training plots and executed notebook are unchanged from V4.0; the training and dataset PDFs retain their V4.0 evidence labels. Runtime charts and documentation updated.
- 15 unit tests passed. Offline Chromium handler harness passed, including cost estimation on a route without a published assessment, delay calculator, chart tooltips, mobile width and support removal. Direct browser transport blocked by environment; Windows and live API tests remain pending. Screenshots are harness evidence; any entered QA cost values are arithmetic test inputs, not market quotations.

## V4.2 changes
- Matte, restrained visual styling, consistently aligned field rows and responsive cards. Advanced voyage/commercial and vessel-limit inputs are grouped in expandable sections. Short information icons describe inputs, key results and charts; tooltips can be opened by click or keyboard.
- Initial editable planning assumptions fill the core calculation forms; the initial VLSFO price uses the dated supplied fuel snapshot. These are **not** verified ship details, operating limits or market quotations. Confirmation checkboxes start unchecked and reset when relevant inputs change. Users must verify both-port limits before confirming compatibility. No synthetic data are added to training or source files.
- Clear all requires confirmation and resets the current form and result. Restore defaults also requires confirmation. Browser localStorage preserves form inputs across navigation and reloads. Use shipment inputs applies the latest shared entered values to relevant forms. A cleared form stays cleared until restored or edited. Exchange-rate settings may remain empty without a valid reference.
- Chart refinements: axis labels, individual historical/forecast points, keyboard/hover readout, forecast boundary, detailed expandable forecast table and descriptive error range. No prediction values changed.
- Removed the two requested documentation/currency sentences from the UI. Currency remains explicit in commercial field units.
- V4.2: 15 unit tests passed; offline Chromium handler harness passed including clear/cancel/restore, persistence, info controls, calculations and mobile width. Direct localhost browser transport remains blocked; Windows and live APIs remain unverified. All data, models, notebook, training plots and metrics are unchanged from V4.1.
