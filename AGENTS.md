# AGENTS.md

Standing brief for coding agents working in `Xaia/gaffer_themes` (a fork of `GafferHQ/gaffer`).

## 1. Goal and Source of Truth

- **Goal:** Build an opt-in, modular UI theme system for Gaffer — with `"calm"` (v3) as the first theme — structured as small, independent pull requests suitable for upstream acceptance into `GafferHQ/gaffer`.
- **Source of truth:** `design/plan/gaffer-v3-upstream-plan.md` (follow its ordered PR list in Section 6 and API shapes in Section 5).
- **Visual/colour reference:** `design/v3-calm/gaffer-v3-colour-delta.md` and the boards in `design/v3-calm/`. Where v3 disagrees with `design/v2-redesign/gaffer-v2-implementation.md` on colour, **v3 wins**.
- **Background only:** `design/v2-redesign/gaffer-v2-implementation.md` (check Section 12 of the plan for verified corrections) and `design/tokens/*.json` + `design/reference/startup/gui/zzTheme.py` (prototype loader; its metadata path is untested and its stylesheet exec-patch is a fork-only workaround).

## 2. Upstream Rules

- **Stock look is the default:** Nothing changes visually or functionally unless a theme is explicitly selected via preference `preferences["ui"]["theme"]` or environment variable `GAFFER_UI_THEME`.
- **Prefer Metadata and Python over C++.**
- **Generic C++ hooks only:** Any C++ change must expose a generic, reusable setting whose default value reproduces today's pixels identically. Never hardcode a specific theme's look in core Gaffer.
- **No new third-party dependencies.**
- **No fork-only hacks** (such as `exec`-patching `_StyleSheet.py` source text) in upstream PR branches.
- **One PR = one independent, self-contained change** with tests and a `Changes.md` entry.

## 3. Gaffer Conventions (Verified Against Repo)

### Code Style (C++ and Python)
- **Indentation:** Tabs only (`\t`), never spaces for indentation. Enforced by CI via `.github/workflows/whitespaceCheck.yml`:
  ```bash
  git -c core.whitespace=indent-with-non-tab,tabwidth=1 diff --check <base_ref> include src python
  ```
- **Spaces inside parentheses/brackets:** Gaffer puts a single space inside non-empty parentheses (e.g. `func( a, b )`, `if( cond )`, `def foo( self, x ) :`, `dict = { "a" : 1 }`), empty parens have no space (`func()`), and Python colons have a leading space (`class Foo( Bar ) :`, `if x :`, `"key" : value`).
- **Braces (C++):** Allman style (opening `{` on its own line).
- **Naming:** `PascalCase` for types/classes/enums, `camelCase` for functions/methods/variables, `m_` prefix for C++ private members, `g_` prefix for file-local globals, leading `_` / `__` for private Python symbols.
- **Copyright header:** Every new source/test file must start with Gaffer's standard 3-clause BSD license header block (`##########################################################################` for Python, `//////////////////////////////////////////////////////////////////////////` for C++). Copy from an adjacent file in the same directory and update the copyright year/holder line.

### Commits, PRs, and `Changes.md`
- **Commit / PR title format:** `Component : Short description` (max 72 chars per line, blank second line for multi-line messages; see `CONTRIBUTING.md`). One logical change per commit.
- **`Changes.md`:** Every user-visible or API change gets an entry at the top of `Changes.md` under the current release (`1.x.x.x (relative to 1.7.x.x)`), in the appropriate section (`Features`, `Improvements`, `Fixes`, `API`, `Breaking Changes`, `Build`), formatted as:
  `- Component : Sentence.`
- **PR template:** Follow `.github/PULL_REQUEST_TEMPLATE.md` (summary, related issues, dependencies, breaking changes + `pr-majorVersion` label if ABI/API breaks, checklist).

### Unit Tests
- Add tests in the matching `python/<Module>Test/` package (e.g. `python/GafferUITest/`).
- Subclass `GafferUITest.TestCase` (or `GafferTest.TestCase` for non-UI tests).
- **Important:** New test classes in `python/GafferUITest/<Name>Test.py` MUST be imported in `python/GafferUITest/__init__.py` so `gaffer test GafferUITest` discovers them.
- Restore any global state (default style, stylesheet overrides, metadata) via `self.addCleanup( ... )`.

## 4. Building and Running Tests

From `SConstruct`, `README.md`, `config/installDependencies.sh`, `apps/test/test-1.py`, and `.github/workflows/main.yml`:

### Prerequisites
- Prebuilt dependencies from `GafferHQ/dependencies` unpacked into `BUILD_DIR`:
  - Linux / macOS:
    ```bash
    ./config/installDependencies.sh ../gaffer-build
    ```
  - Windows / cross-platform:
    ```powershell
    python .github/workflows/main/installDependencies.py --dependenciesDir .\build
    ```
- Compiler & tools: `scons` (>= 3.0.2), C++20 compiler (CI uses GCC 14.2.1 on Linux / MSVC x64 on Windows / Clang on macOS), `inkscape` (for SVG resources), and on headless Linux `Xvfb` + Mesa/WM for GUI/GL tests.
- **Required env var:** `PYTHONUTF8=1` (enforced by `SConstruct` L53-58 whenever the system locale is not UTF-8, including Windows).

### Build Commands
- Local build:
  ```bash
  PYTHONUTF8=1 scons -j 4 build BUILD_DIR=../gaffer-build BUILD_TYPE=RELEASE
  ```
  (On Windows PowerShell: `$env:PYTHONUTF8 = "1"; scons -j 4 build BUILD_DIR=.\build BUILD_TYPE=RELEASE`, using an MSVC x64 developer environment.)
- CI build reference (`.github/workflows/main.yml` L237):
  ```bash
  PYTHONUTF8=1 scons -j 4 build BUILD_TYPE=RELEASE OPTIONS=.github/workflows/main/sconsOptions
  ```

### Test Commands
- Run all tests:
  ```bash
  <BUILD_DIR>/bin/gaffer test
  ```
  (On Windows: `<BUILD_DIR>\bin\gaffer.cmd test -excludedCategories performance`)
- Run a single module, class, or test method:
  ```bash
  <BUILD_DIR>/bin/gaffer test GafferUITest
  <BUILD_DIR>/bin/gaffer test GafferUITest.StandardStyleTest
  <BUILD_DIR>/bin/gaffer test GafferUITest.StyleSheetTest
  ```
- Whitespace check (always run before committing):
  ```bash
  git -c core.whitespace=indent-with-non-tab,tabwidth=1 diff --check <upstream_base> include src python
  ```

### Local Verification Note (Current Machine)
- As of this brief, this Windows workspace has **Python 3.11.9 only** — no `scons`, no MSVC `cl.exe`, no `PySide6`, and no Gaffer dependencies build (`build/` does not exist).
- Therefore, C++ compilation and `gaffer test` **cannot be executed locally** until a Gaffer build/dependency tree is installed. Pure-Python syntax checks, whitespace checks, and standalone stylesheet generation/normalisation checks (mocking `PySide6` when needed) *can* be run locally. Always state clearly what was and was not verified.

## 5. Branch Workflow

- **Fork `main` vs upstream base:** Fork `main` carries fork-only reference material (`design/`, `AGENTS.md`) on top of upstream Gaffer (`3cce433fa`, Merge PR #7310).
- **Upstream PR branches:**
  - Name format: `theme/prNN-short-name` (e.g. `theme/pr01-style-binding`, `theme/pr02-stylesheet-tokens`, `theme/pr03-stylesheet-override`).
  - **Cut every independent PR branch from the clean upstream base commit** (`3cce433fa` / `upstream/main`), **NOT** from fork `main` — so that `design/`, `AGENTS.md`, and unrelated changes are **never** included in an upstream PR.
  - If a later PR has a hard dependency on an unmerged earlier PR (e.g. PR 8 depending on PR 6), note the dependency in the PR description and stack only when required.
- Never push directly to `main` and never open PRs against `GafferHQ/gaffer` without explicit user instruction.

## 6. Ask Before Proceeding

Always stop and ask the user before:
- Changing any default visual value or stock Gaffer behaviour.
- Making any ABI-breaking change (e.g. appending to `StandardStyle::Color` in PR 9, which changes `LastColor` and `m_colors` layout).
- Adding any third-party dependency.
- Implementing anything listed as a maintainer discussion item in Section 10 of `design/plan/gaffer-v3-upstream-plan.md` (including PR 4's public `GafferUI.Themes` registry API, `ui.theme` preference naming, `nodule:shape` footprint changes, or replacing existing UX).

## 7. Repository Notes

- **GitHub Actions:** GitHub Actions minutes are exhausted on this fork. Do **not** enable, edit to trigger, or dispatch workflows.
- **Fork-only files:** The `design/` directory and `AGENTS.md` are fork-only reference/brief material and must **never** appear in any upstream PR branch or commit.
