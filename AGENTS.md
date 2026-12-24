# AGENTS.md — flext-web

Law: `~/.agents/rules/law.md`. Workspace contract: the branch-matched
[FLEXT root](https://github.com/flext-sh/flext/blob/0.12.0-dev/AGENTS.md)
(`../AGENTS.md` inside the workspace). This file holds only this package's facts.

**Package:** `flext_web` · deps: `flext-cli`, `flext-core`

## Overview

Modern web interface for the FLEXT platform.

## Structure

```text
src/flext_web/
├── api.py __main__.py    # FlextWeb facade (inherits FlextService)
├── base.py utilities.py
├── services/
├── constants.py typings.py protocols.py models.py               # AUTO-GENERATED facets
└── _settings.py _models/ _protocols/
```

## Code Map

| Symbol     | Kind  | Location | Role                                                        |
| ---------- | ----- | -------- | ----------------------------------------------------------- |
| `FlextWeb` | class | `api.py` | facade; inherits `FlextService` → `FlextWeb.fetch_global()` |

## Conventions (specific to this package)

- Keep web behavior in the service/facade layer; treat generated declaration facets as
  data-only.
- Response payloads typed via `t.Web.*` aliases (never raw dict / `m.Dict`).
- Model components moved into `_models/_web` are composed through that package's
  declared exports; the parent `_models` package does not promote nested leaves.
- HTTP routes derive from core service operations through `web.application` /
  `web.serve` (ADR-019 Decision 5, epic `flext-itpd1.11.8`); FastAPI, Starlette and
  uvicorn stay private to `u.Web`/`t.Web`, never imported by consumers.
- Config/settings canonical pattern: ADR-005 (SSOT) and ADR-024 (DI config contract).
- Codemod governance (ast-grep + make mod): ADR-014.

## Commands

Run from the workspace root (selector-free; the root dispatcher routes to every
member — `PROJECT=` is not a root Make variable):

```bash
make check
make tests
```
