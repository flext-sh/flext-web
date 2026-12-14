"""Unit tests for the public service surface exposed by `web`.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import flext_web
import tests
from tests import fixtures, p


class TestsFlextWebService:
    """Tests for the canonical web service layer through `web`."""

    @staticmethod
    def test_authenticate_success() -> None:
        """Authentication succeeds for the canonical test credentials."""
        credentials = fixtures.TestsFlextWebAuthFixture().credentials
        result = flext_web.web.authenticate(credentials)
        tests.tm.ok(result)
        tests.tm.that(result.value.user_id, eq=credentials.username)

    @staticmethod
    def test_authenticate_failure() -> None:
        """Authentication fails for invalid credentials."""
        canonical = fixtures.TestsFlextWebAuthFixture()
        credentials = canonical.credentials.model_copy(
            update={"username": canonical.rejected_username},
        )
        result = flext_web.web.authenticate(credentials)
        tests.tm.fail(result)
        tests.tm.that(result.error, has="authenticate")

    @staticmethod
    def test_register_user_success() -> None:
        """User registration succeeds for valid input."""
        credentials = fixtures.TestsFlextWebAuthFixture().credentials
        result = flext_web.web.register_user(
            tests.m.Web.UserData(
                username="newuser",
                email="newuser@example.com",
                password=credentials.password,
            ),
        )
        tests.tm.ok(result)
        tests.tm.ok(result.value.created)

    @staticmethod
    def test_register_user_rejects_numeric_username() -> None:
        """Numeric-only usernames are rejected."""
        credentials = fixtures.TestsFlextWebAuthFixture().credentials
        result = flext_web.web.register_user(
            tests.m.Web.UserData(
                username="12345",
                email="numeric@example.com",
                password=credentials.password,
            ),
        )
        tests.tm.fail(result)

    @staticmethod
    def test_create_get_list_app_cycle() -> None:
        """Applications are created through protocol-backed runtime state."""
        create_result = flext_web.web.create_app(
            tests.m.Web.AppData(name="test-app", host="127.0.0.1", port=8182),
        )
        tests.tm.ok(create_result)
        app = create_result.value
        get_result = flext_web.web.fetch_app(app.id)
        list_result = flext_web.web.list_apps()
        tests.tm.ok(get_result)
        tests.tm.ok(list_result)
        tests.tm.that(get_result.value.id, eq=app.id)
        tests.tm.that(
            any(listed_app.id == app.id for listed_app in list_result.value),
            eq=True,
        )

    @staticmethod
    def test_start_and_stop_app_cycle() -> None:
        """Applications transition through running and stopped states."""
        create_result = flext_web.web.create_app(
            tests.m.Web.AppData(name="runtime-app", host="127.0.0.1", port=8183),
        )
        tests.tm.ok(create_result)
        app_id = create_result.value.id
        start_result = flext_web.web.start_app(app_id)
        tests.tm.ok(start_result)
        tests.tm.that(start_result.value.status, eq="running")
        stop_result = flext_web.web.stop_app(app_id)
        tests.tm.ok(stop_result)
        tests.tm.that(stop_result.value.status, eq="stopped")

    @staticmethod
    def test_entity_crud_cycle() -> None:
        """Generic entity CRUD remains available on the canonical service."""
        create_result = flext_web.web.create_entity(
            tests.m.Web.EntityData(data={"key": "value"})
        )
        tests.tm.ok(create_result)
        entity_id = str(create_result.value.data["id"])
        get_result = flext_web.web.fetch_entity(entity_id)
        list_result = flext_web.web.list_entities()
        tests.tm.ok(get_result)
        tests.tm.ok(list_result)
        tests.tm.that(get_result.value.data["key"], eq="value")
        tests.tm.that(list_result.value, length=1)

    @staticmethod
    def test_health_dashboard_and_capabilities() -> None:
        """Health, dashboard and capability projections stay coherent."""
        tests.tm.ok(flext_web.web.initialize_routes())
        tests.tm.ok(flext_web.web.configure_middleware())
        health_result = flext_web.web.health_status()
        dashboard_result = flext_web.web.dashboard()
        capabilities_result = flext_web.web.api_capabilities()
        tests.tm.ok(health_result)
        tests.tm.ok(dashboard_result)
        tests.tm.ok(capabilities_result)
        tests.tm.that(health_result.value.service, eq="flext-web")
        tests.tm.ok(dashboard_result.value.routes_initialized)
        tests.tm.that(capabilities_result.value, has="framework_management")

    @staticmethod
    def test_start_and_stop_service() -> None:
        """Service start bootstraps a runtime application and stop tears it down."""
        start_result = flext_web.web.start_service(host="127.0.0.1", port=8184)
        tests.tm.ok(start_result)
        status_result = flext_web.web.service_status()
        tests.tm.ok(status_result)
        tests.tm.that(status_result.value.status, eq="operational")
        apps_result = flext_web.web.list_apps()
        tests.tm.ok(apps_result)
        tests.tm.ok(any(app.status == "running" for app in apps_result.value))
        stop_result = flext_web.web.stop_service()
        tests.tm.ok(stop_result)
        stopped_status = flext_web.web.service_status()
        tests.tm.ok(stopped_status)
        tests.tm.that(stopped_status.value.status, eq="stopped")

    @staticmethod
    def test_get_service_status() -> None:
        """Structured service status is exposed by the service layer itself."""
        result = flext_web.web.service_status()
        tests.tm.ok(result)
        tests.tm.that(result.value.service, eq=tests.c.Web.SERVICE_NAME_API)
        tests.tm.that(result.value.capabilities, has="fastapi_support")

    @staticmethod
    def _is_service_rules(candidate: p.Base) -> bool:
        """Report structural conformance without a type-narrowed argument.

        Returns:
            The resulting ``bool``.

        """
        return isinstance(candidate, p.Web.WebServiceRules)

    def test_web_satisfies_its_own_service_rules_protocol(self) -> None:
        """The real composed facade structurally satisfies its own protocol."""
        tests.tm.ok(self._is_service_rules(flext_web.web))
        result = flext_web.web.validate_business_rules()
        tests.tm.ok(result)
        tests.tm.ok(result.value)
