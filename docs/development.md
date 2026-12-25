# Development Guide - flext-web

<!-- TOC START -->

- [Current Architecture](#current-architecture)
- [Development Workflow](#development-workflow)
- [Public API Rule](#public-api-rule)
- [Settings Rule](#settings-rule)
- [Service Rule](#service-rule)
- [Operations over HTTP](#operations-over-http)
- [Quality Rule](#quality-rule)

<!-- TOC END -->

## Current Architecture

`flext-web` is centered on one canonical public facade:

```python
from flext_web import web
```

Current source layout:

- `api.py`: thin public facade and shared `web` instance
- `app.py`: FastAPI app factory
- `base.py`: common service base with typed runtime settings
- `_settings.py`: direct namespaced settings singleton and model
- `services/`: canonical service implementations
- `protocols.py`: runtime protocol and registry behavior
- `models.py`, `constants.py`, `typings.py`, `utilities.py`: SSOT support tiers

## Development Workflow

Run from the active workspace/worktree root. For a standalone checkout, this is
the repository root. In a physical FLEXT workspace, stay at the workspace root;
use `ALL=Y` with test verbs when the run must include every governed member.

```bash
make setup
ai-hub run -- make lints
ai-hub run -- make check
ai-hub run -- make tests
```

In a normal local invocation, `make check` regenerates exports and lazy
initialization, applies repairs and formatting, and validates the result. CI and commit hooks
validate committed output without applying those repairs.

## Public API Rule

- Operational code should prefer `web`.
- Tests and examples should exercise the public facade, not internal service classes.
- `api.py` stays thin; behavior belongs in services, settings, protocols or app
  factories.

## Settings Rule

Configuration access is namespaced and direct:

```python
from flext_web import FlextWebSettings, settings
from tests import tm

runtime_settings = FlextWebSettings(
    Web={"host": "localhost", "port": 8080}, debug=settings.debug
)
tm.that(runtime_settings.Web.host, eq="localhost")
```
## Service Rule

Lifecycle operations stay on the facade:

```python
from flext_web import web

assert web.get_service_status().success
assert web.start_service(host="127.0.0.1", port=8080).success
assert web.stop_service().success
```
## Operations over HTTP

`web.application` serves the operations a service declares, without a hand-written route
(ADR-041). The consumer names what it publishes and injects who may call it:

```python
from __future__ import annotations

from flext_core import c, h, p, r, s

from flext_web import web


class Clock(s[str]):
    """Tell the zone."""

    zone: str = "UTC"

    @h.query()
    def show(self) -> p.Result[str]:
        """Show the zone.

        Returns:
            The zone.

        """
        return r[str].ok(self.zone)


class Closed:
    """Admit nobody."""

    @staticmethod
    def authorize(
        authorization: str, *, required_scope: str | None = None
    ) -> p.Result[frozenset[str]]:
        """Refuse every caller.

        Returns:
            The refusal.

        """
        return r[frozenset[str]].fail(
            f"no access to {required_scope}",
            error_code=c.ErrorCode.AUTHENTICATION_ERROR,
        )


served = web.application(Clock, names=("show",), provide=Clock, authorizer=Closed())
if served.failure:
    raise RuntimeError(served.error)
```

- A query answers `GET /operations/<name>` and a command `POST /operations/<name>`.
- `names` and `authorizer` have no default. An unknown name raises `TypeError`; a job or
  an operation that needs a change ticket is refused.
- The caller is admitted to `operation.scope` before the input is read, and the service
  is built only for a valid input. The Keycloak provider of `flext-auth` fits the port.
- `c.Web.OPERATION_FAILURE_STATUS` maps each failure code to a status. Any other code is
  a 500, and the cause of a server-side failure goes to the log, never to the caller.

## Quality Rule

Run the lint gate, the single `make check` gate and the native incremental Testmon route:

```bash
ai-hub run -- make lints
ai-hub run -- make check
ai-hub run -- make tests
```

Use `make tests-full` when complete test-inventory qualification is required.
In a physical workspace, `make tests ALL=Y` and `make tests-full ALL=Y` include
every governed member.
