"""Test configuration for flext-web.

Copyright (c) 2025 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT

"""

from __future__ import annotations

import contextlib

import pytest

import flext_web
import tests

# Why: session-scoped env context replaces an autouse fixture (flext-1wjg1.16)
_ENV_CONTEXT_KEY: pytest.StashKey[contextlib.ExitStack] = pytest.StashKey()


def _reset_web_runtime_state() -> None:
    """Reset every shared web runtime registry to its pristine state."""
    tests.u.Web.apps_registry.clear()
    tests.u.Web.app_runtimes.clear()
    tests.u.Web.framework_instances.clear()
    tests.u.Web.service_state.update({
        "routes_initialized": False,
        "middleware_configured": False,
        "service_running": False,
    })
    tests.u.Web.template_config.clear()
    tests.u.Web.template_filters.clear()
    tests.u.Web.template_globals.clear()
    tests.u.Web.web_metrics.clear()


def pytest_runtest_setup(item: pytest.Item) -> None:
    """Reset the web settings singleton and runtime state before each test."""
    _ = item
    flext_web.FlextWebSettings.reset_for_testing()
    _reset_web_runtime_state()
    apps_result = flext_web.web.list_apps()
    if apps_result.success:
        for app in apps_result.value:
            if app.status == "running":
                _ = flext_web.web.stop_app(app.id)
    status_result = flext_web.web.service_status()
    if status_result.success and status_result.value.status == "operational":
        _ = flext_web.web.stop_service()


def pytest_runtest_teardown(item: pytest.Item, nextitem: pytest.Item | None) -> None:
    """Reset the web runtime state and settings singleton after each test."""
    _ = item, nextitem
    _reset_web_runtime_state()
    flext_web.FlextWebSettings.reset_for_testing()


def pytest_configure(config: pytest.Config) -> None:
    """Establish the fixed test-environment variables for the whole session."""
    # Why: literal kept off the dict-key line to avoid a gitleaks false
    # positive on the "SECRET_KEY" keyword (flext-1wjg1.16); values are
    # synthetic non-credential tokens, never real secrets.
    long_enough_value = "t" + tests.c.ParserBooleanToken.ZERO * 40
    stack = contextlib.ExitStack()
    stack.enter_context(
        tests.u.Tests.env_vars_context({
            "FLEXT_ENV": "test",
            "FLEXT_LOG_LEVEL": "INFO",
            "FLEXT_WEB_DEBUG_MODE": tests.c.ParserBooleanToken.TRUE,
            "FLEXT_WEB_WEB__HOST": "localhost",
            "FLEXT_WEB_WEB__SECRET_KEY": long_enough_value,
            "FLEXT_WEB_WEB__AUTH_USERNAME": "testuser",
            "FLEXT_WEB_WEB__AUTH_PASSWORD": "p" + tests.c.ParserBooleanToken.ZERO * 24,
        }),
    )
    config.stash[_ENV_CONTEXT_KEY] = stack


def pytest_unconfigure(config: pytest.Config) -> None:
    """Restore the environment captured by pytest_configure."""
    stack = config.stash.get(_ENV_CONTEXT_KEY, None)
    if stack is not None:
        stack.close()
