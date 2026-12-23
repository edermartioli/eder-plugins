---
name: "python-science-framework"
description: "Use when starting a new pip-installable Python package for scientific or data-reduction tools, with an API library, command-line tools, managed dependencies, tests, docs, notebooks and a release script."
---

# Baseline Python framework for scientific tools

Build a small, working, tested baseline that domain-specific functions and applications can be added to later. The baseline contains placeholder algorithms on synthetic data; it is not the place to guess at the real science.

## 1. Settle the inputs

Take these from the request. Ask only for what is missing and matters, in one message:

- **Package name.** Renaming later touches every file, so settle it first. The distribution name may use hyphens (`my-tool`); the import name must use underscores (`my_tool`).
- **Command prefix** for the console scripts (`mytool-info`, `mytool-process`).
- **License.** Default: GPL-3.0-only.
- **GitHub owner/repo** for the project URLs. If unknown, use a visible placeholder and say so at the end.
- **Domain**, only to choose sensible names for the synthetic data.

## 2. Layout

```
<dist-name>/
├── pyproject.toml  README.md  CHANGELOG.md  LICENSE  .gitignore
├── requirements.txt           # runtime dependencies (single source)
├── requirements-dev.txt       # test, notebook and build tools
├── src/<import_name>/
│   ├── __init__.py            # docstring, __version__, re-exports api
│   ├── api/                   # library layer: all the science
│   │   ├── messages.py        # instructive logging
│   │   ├── datasets.py        # data container + synthetic generator
│   │   ├── io.py              # load/save
│   │   ├── processing.py      # algorithms + run_pipeline
│   │   └── visualization.py   # plots returning Figure objects
│   └── tools/                 # application layer: thin CLI wrappers
│       ├── info.py
│       └── process.py
├── tests/      test_api.py, test_tools.py, test_dependencies.py
├── examples/   basic_reduction.py
├── notebooks/  01_getting_started.ipynb, 02_reduction_pipeline.ipynb
├── docs/       architecture.md
└── scripts/    release.sh
```

Create directories with explicit paths. The shell may be plain `sh`, where `{a,b}` is not expanded and creates literally named folders.

## 3. Design rules

Write these into `docs/architecture.md` and follow them in the code:

1. **Library first.** `api` never imports from `tools`. Tools hold only argument parsing, API calls and exit codes, so anything a tool does can be reproduced in a notebook, script or Python session.
2. **No in-place changes.** Processing functions copy the input and return a new object.
3. **Traceability.** Each step appends a timestamped entry to the object's `history`, which is saved with the data.
4. **Instructive messages.** Each step says what it does, why, and reports a quality figure.

Template for every processing function:

```python
def my_step(ds: Dataset, param: float = 1.0) -> Dataset:
    """One-line summary. (numpydoc Parameters / Returns)"""
    log.step("My step")
    log.hint("Why this matters and what to check afterwards.")
    out = ds.copy()
    # ... modify out ...
    out.log_step(f"my_step(param={param})")
    log.success("My step done (quality figure).")
    return out
```

## 4. Module contents

- **messages**: `get_logger()` returning a `LoggerAdapter` with `step`, `hint`, `success`; `set_verbosity("quiet" | "normal" | "debug")`; colour only when stdout is a terminal.
- **datasets**: a dataclass with data, optional errors, `meta` and `history`; shape validation; `copy`, `log_step`, `summary`; a seeded `make_synthetic()` with signal, background, noise and outliers, so nothing needs external files.
- **io**: one lossless format (`.npz` with meta and history as JSON, `allow_pickle=False`) and one portable format (`.csv`). Clear errors for missing files and unknown extensions.
- **processing**: two or three template steps (outlier rejection, background subtraction, normalization) plus `run_pipeline()`.
- **visualization**: single, before/after and per-stage plots. Each returns the Figure and takes `show=False, savepath=None`.
- **tools**: each has `build_parser()` and `main(argv=None) -> int`, returns 1 with a readable message on bad input, and offers `--quiet` and a plot option.

## 5. Dependencies

The requirements files are the only place dependencies are listed. `pyproject.toml` reads them, so `pip install` checks each library, installs what is missing and upgrades what is too old. Never repeat the list in `pyproject.toml`, and never install packages from inside the code at import time.

`requirements.txt` holds only what the package imports at run time:

```
# Runtime dependencies (read by pyproject.toml)
numpy>=1.22
matplotlib>=3.5
```

`requirements-dev.txt` holds everything else:

```
# Development dependencies (the "dev" extra)
pytest>=7.0
pytest-cov
packaging
jupyter
nbformat
build
```

In `pyproject.toml`:

```toml
[build-system]
requires = ["setuptools>=77.0.3"]
build-backend = "setuptools.build_meta"

[project]
# name, version, readme, license, requires-python, ...
dynamic = ["dependencies", "optional-dependencies"]

[tool.setuptools.dynamic]
dependencies = { file = ["requirements.txt"] }
optional-dependencies.dev = { file = ["requirements-dev.txt"] }
```

Rules for the files:

- Give minimum versions (`>=`) that the code really needs and that pass the minimum-version test in section 9. Add an upper limit only for a known incompatibility, with a comment saying why. Exact pins (`==`) cause conflicts with the user's other packages.
- Use markers for conditional needs, such as `tomli>=1.1; python_version < "3.11"`.
- Write plain requirement lines and comments only. pip options such as `-r other.txt`, `-e .` or `--index-url` do not belong in a file that setuptools reads.
- Use distribution names, which can differ from import names (`scikit-image` is imported as `skimage`).
- When a new import is added to `src/`, add it to `requirements.txt` in the same change and note it in the CHANGELOG.

`tests/test_dependencies.py` checks the installed environment against what the package declares:

```python
"""Every declared runtime dependency is installed at an accepted version."""
from importlib.metadata import requires, version

import pytest
from packaging.requirements import Requirement

DIST = "<dist-name>"
RUNTIME = [r for r in map(Requirement, requires(DIST) or [])
           if r.marker is None or r.marker.evaluate({"extra": ""})]


def test_dependencies_are_declared():
    assert RUNTIME


@pytest.mark.parametrize("req", RUNTIME, ids=str)
def test_dependency_installed(req):
    assert req.specifier.contains(version(req.name), prereleases=True)
```

Document these in the README's installation section:

```bash
python -m venv .venv && source .venv/bin/activate   # recommended
pip install .               # package + runtime dependencies
pip install -e '.[dev]'     # editable, plus development tools
pip check                   # report missing or conflicting libraries
```

Repeating the install command repairs an environment where a dependency was removed. An editable install does not notice later edits to the requirements files, so run it again after changing them.

## 6. Packaging

- `src` layout (`[tool.setuptools.packages.find] where = ["src"]`), setuptools backend, `requires-python = ">=3.9"`.
- Declare the license as an SPDX expression, which needs setuptools 77 or newer:

  ```toml
  license = "GPL-3.0-only"
  license-files = ["LICENSE"]
  ```

  Do not use the old table form (`license = { text = "..." }`) or a `License ::` classifier. Both are deprecated, and setuptools has announced that builds using the table form stop being supported after 2027-02-18.
- Register tools under `[project.scripts]`.
- Read `__version__` from `importlib.metadata` using the **distribution** name, so the version lives only in `pyproject.toml`.
- Get the full license text from an authoritative source, such as the SPDX license-list-data repository on GitHub, and check it is complete. Never type it from memory.
- CHANGELOG in Keep a Changelog format, with an `[Unreleased]` section and a dated `[0.1.0]`.
- `.gitignore`: virtual environments, caches, build output, notebook checkpoints and generated data. Make sure its patterns do not hide files the repository needs.

## 7. Notebooks

Generate them with `nbformat`, not hand-written JSON. The first covers the data container, I/O, plots and verbosity. The second walks through the pipeline one step at a time, with a "what to check" note after each plot and the command-line equivalent at the end.

## 8. Release script

`scripts/release.sh <version> [--dry-run]`, using `set -euo pipefail`:

1. Check for a clean tree, the main branch, a version matching `pyproject.toml`, a matching CHANGELOG section, an unused tag, and `gh` being available.
2. Run `pip check` and the tests, then build the sdist and wheel.
3. Use the CHANGELOG section as the release notes.
4. On `--dry-run`, print the notes and artifacts and stop. Otherwise tag, push and run `gh release create` with the artifacts.

Never run a real release or push unless the user asks for it.

## 9. Verify before delivering

Run all of these and fix what fails:

1. In a **new virtual environment**, `pip install -e '.[dev]'`, `pip check`, then `python -m pytest -q`. An environment that already has the libraries hides a missing requirement.
2. The example script from a scratch directory, then each console script on the file it produced, in the same command.
3. Every notebook with `jupyter nbconvert --to notebook --execute --inplace`, then clear the outputs and delete generated files.
4. `python -m build` into a temporary directory. Confirm that the sdist contains both requirements files and that the build output has no deprecation warnings.
5. Install the wheel alone in a second new environment, without the dev extra. Run `pip check`, import every module and run each tool's `--help`. This catches a development-only library imported by the package.
6. Run the tests with the **minimum versions** in `requirements.txt`, on the oldest supported Python. With `uv` (`pip install uv`), from the project folder:

   ```bash
   uv venv -p 3.9 /tmp/minenv
   uv pip install -p /tmp/minenv --resolution lowest-direct -r requirements.txt
   uv pip install -p /tmp/minenv --no-deps <build-dir>/*.whl
   uv pip install -p /tmp/minenv pytest packaging
   uv pip list -p /tmp/minenv      # confirm the minimums were installed
   /tmp/minenv/bin/python -m pytest -q
   ```

   Install from `requirements.txt` first, as shown. Applying `lowest-direct` to the wheel does not select the declared minimums and can give a mix of versions that do not work together. If a test fails, fix the code or raise the minimum version. If `uv` or that Python version is unavailable, say that this test was not run.
7. `bash -n scripts/release.sh` and its `--help`. The full release cannot be tested without the user's GitHub access, so say that.

Tests should also cover reproducibility of the synthetic data, shape validation, save/load round trips, each processing step, inputs left unmodified, history entries, error paths, and each tool end to end through `main([...])`.

## Known pitfalls

- **NumPy 2** introduced `np.trapezoid`, and `np.trapz` was later removed. Use `getattr(np, "trapezoid", None) or np.trapz`, in the tests as well.
- **Matplotlib without a display**: call `matplotlib.use("Agg")` in tests and example scripts before pyplot is imported.
- **Hidden errors**: piping to `tail` or `/dev/null` hides failures. Check the exit code or the expected output files.
- **Renaming**: replace the import name, distribution name, command names and display name separately. A blanket replace puts hyphens into class names and imports. Afterwards, search for the old name, including `DIST` in `test_dependencies.py`, reinstall and rerun everything in section 9.
- **Cleaning up** `*.egg-info` can break an editable install. Reinstall before running anything else.

## 10. Deliver

Zip the project without virtual environments, `__pycache__`, `.pytest_cache`, `*.egg-info` or build output, and send that one file. Report briefly what was built, what was run and passed, what could not be tested, and any placeholders left to fill in. Then ask for the first real library function or application.