"""Unit tests for the canonical flext-web facade.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import flext_infra

import flext_web
import tests


class TestsFlextWebApi:
    """Tests for the public `web` facade and its class interface."""

    @staticmethod
    def test_create_fastapi_app_success() -> None:
        """The facade creates FastAPI applications directly."""
        result = flext_web.web.create_fastapi_app()
        tests.tm.ok(result)

    @staticmethod
    def test_settings_factory_success() -> None:
        """Validated settings can be built through the settings class."""
        settings = flext_web.web.settings.clone(
            Web={"host": "localhost", "port": 8080},
            debug=True,
        )
        tests.tm.that(settings.Web.host, eq="localhost")
        tests.tm.that(settings.Web.port, eq=8080)
        tests.tm.ok(settings.debug)

    @staticmethod
    def test_settings_factory_rejects_invalid_values() -> None:
        """Invalid settings fail validation without xfail wrappers."""
        with flext_infra.FlextInfraTestRunner.nodes.raises(tests.c.ValidationError):
            _ = flext_web.web.settings.clone(
                Web={"host": "localhost", "port": -1}, debug=True
            )
        with flext_infra.FlextInfraTestRunner.nodes.raises(tests.c.ValidationError):
            _ = flext_web.web.settings.clone(Web={"host": "", "port": 8080})

    @staticmethod
    def test_validate_settings_success() -> None:
        """Settings validation succeeds for a valid namespaced instance."""
        settings = flext_web.web.settings.clone(
            Web={
                "host": "localhost",
                "port": 8080,
                "secret_key": "k" + tests.c.ParserBooleanToken.ZERO * 40,
            },
            debug=True,
        )
        validated = type(settings).model_validate(settings.model_dump())
        tests.tm.that(validated.Web.host, eq="localhost")

    @staticmethod
    def test_get_service_status() -> None:
        """The facade exposes structured service status."""
        result = flext_web.web.service_status()
        tests.tm.ok(result)
        status = result.value
        tests.tm.that(status, is_=tests.m.Web.ServiceResponse)
        tests.tm.that(status.service, eq="flext-web-api")
        tests.tm.that(status.capabilities, has="settings_namespace_registered")

    @staticmethod
    def test_get_api_capabilities() -> None:
        """The facade reports its canonical public capabilities."""
        result = flext_web.web.api_capabilities()
        tests.tm.ok(result)
        capabilities = result.value
        tests.tm.that(capabilities, has="application_management")
        tests.tm.that(capabilities, has="framework_management")
        tests.tm.that(capabilities, has="service_management")

    @staticmethod
    def test_settings_property_uses_registered_namespace() -> None:
        """The facade exposes typed settings through `web.settings`."""
        runtime_settings = flext_web.web.settings
        application = flext_web.web.create_fastapi_app()
        tests.tm.ok(application)
        tests.tm.that(application.value.title, eq=runtime_settings.Web.app_name)
        tests.tm.that(application.value.version, eq=runtime_settings.Web.version)
