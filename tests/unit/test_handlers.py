"""Unit tests for public behavior backed by web handlers.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import sys

import pytest

import flext_web
import tests


class TestsFlextWebHandlers:
    """Tests for handler-backed behavior exposed through `web`."""

    _allocated_ports: list[int]

    def setup_method(self) -> None:
        """Reset per-test port allocation tracking."""
        self._allocated_ports = []

    def teardown_method(self) -> None:
        """Release ports reserved for each test method."""
        for port in self._allocated_ports:
            tests.u.Tests.TestPortManager.release_port(port)

    def _next_port(self) -> int:
        """Reserve and return a unique port for the current test.

        Returns:
            The resulting ``int``.

        """
        port = tests.u.Tests.TestPortManager.allocate_port()
        self._allocated_ports.append(port)
        return port

    def test_list_apps_uses_public_registry(self) -> None:
        """Applications are listed through the public facade."""
        create_result = flext_web.web.create_app(
            tests.m.Web.AppData(
                name="test-app", host="localhost", port=self._next_port()
            ),
        )
        tests.tm.ok(create_result)
        result = flext_web.web.list_apps()
        tests.tm.ok(result)
        tests.tm.that(result.value, is_=list)
        tests.tm.ok(any(app.name == "test-app" for app in result.value))

    @staticmethod
    @pytest.mark.slow
    def test_invalid_setting_fails_at_use_never_at_import() -> None:
        """Importing builds no settings; creating with a default does."""
        invalid = tests.m.Cli.RunRequest(env={"FLEXT_WEB_WEB__PORT": "-1"})
        for arguments in (
            ["-c", "import flext_web, flext_web.cli, flext_web.services.handlers"],
            [
                "-c",
                (
                    "import flext_cli, flext_web.cli; "
                    "raise SystemExit('cli' in vars(flext_cli))"
                ),
            ],
            ["-m", "flext_web", "--help"],
        ):
            tests.tm.ok(tests.u.Cli.run([sys.executable, *arguments], invalid))
        used = tests.u.Cli.run(
            [
                sys.executable,
                "-c",
                "import flext_web; flext_web.web.handle_create_app('demo-app')",
            ],
            invalid,
        )
        tests.tm.fail(used)
        tests.tm.that(used.error, has="ValidationError")
        tests.tm.that(used.error, has="Web.port")

    @staticmethod
    @pytest.mark.slow
    def test_handle_create_app_defaults_come_from_settings() -> None:
        """Omitted host and port are read from settings; explicit values win."""
        configured = tests.u.Cli.run(
            [
                sys.executable,
                "-c",
                (
                    "import flext_web; app = "
                    "flext_web.web.handle_create_app('demo-app').unwrap(); "
                    "print(app.host, app.port)"
                ),
            ],
            tests.m.Cli.RunRequest(
                env={
                    "FLEXT_WEB_WEB__HOST": "127.0.0.2",
                    "FLEXT_WEB_WEB__PORT": "8765",
                }
            ),
        )
        tests.tm.ok(configured)
        tests.tm.that(configured.value.stdout, has="127.0.0.2 8765")
        explicit = flext_web.web.handle_create_app("demo-app", 8123, "127.0.0.1")
        tests.tm.ok(explicit)
        tests.tm.that(explicit.value.port, eq=8123)
        tests.tm.that(explicit.value.host, eq="127.0.0.1")

    @staticmethod
    def test_health_check_projection() -> None:
        """Health state is exposed through the public facade."""
        result = flext_web.web.health_status()
        tests.tm.ok(result)

    @staticmethod
    def test_service_status_projection() -> None:
        """Service metadata is exposed through the public facade."""
        result = flext_web.web.service_status()
        tests.tm.ok(result)

    def test_create_app_through_public_facade(self) -> None:
        """Application creation goes through the public facade."""
        port = self._next_port()
        result = flext_web.web.create_app(
            tests.m.Web.AppData(name="test-app", host="localhost", port=port),
        )
        tests.tm.ok(result)
        app = result.value
        tests.tm.that(app.name, eq="test-app")
        tests.tm.that(app.port, eq=port)
        tests.tm.that(app.host, eq="localhost")

    def test_app_registry_integration(self) -> None:
        """Created applications remain visible through the public registry."""
        create_result = flext_web.web.create_app(
            tests.m.Web.AppData(
                name="test-app", host="localhost", port=self._next_port()
            ),
        )
        tests.tm.ok(create_result)
        app = create_result.value
        list_result = flext_web.web.list_apps()
        tests.tm.ok(list_result)
        tests.tm.that(
            any(listed_app.id == app.id for listed_app in list_result.value),
            eq=True,
        )

    def test_protocol_implementation(self) -> None:
        """Public app lifecycle operations remain coherent."""
        create_result = flext_web.web.create_app(
            tests.m.Web.AppData(name="test", host="localhost", port=self._next_port()),
        )
        tests.tm.ok(create_result)
        list_result = flext_web.web.list_apps()
        tests.tm.ok(list_result)

    @staticmethod
    def test_public_identifier_validation_errors() -> None:
        """Invalid public identifiers fail before runtime mutation."""
        start_result = flext_web.web.start_app("")
        tests.tm.fail(start_result)
        stop_result = flext_web.web.stop_app("")
        tests.tm.fail(stop_result)

    @staticmethod
    def test_application_handler_start_app_not_found() -> None:
        """Starting an unknown app fails through the public API."""
        result = flext_web.web.start_app("nonexistent-id")
        tests.tm.fail(result)
        tests.tm.that(result.error, none=False)
        tests.tm.that(result.error, has="not found")

    @staticmethod
    def test_application_handler_stop_app_not_found() -> None:
        """Stopping an unknown app fails through the public API."""
        result = flext_web.web.stop_app("nonexistent-id")
        tests.tm.fail(result)
        tests.tm.that(result.error, none=False)
        tests.tm.that(result.error, has="not found")

    @staticmethod
    def test_handle_start_app_invalid_type() -> None:
        """App lifecycle public API rejects unknown app identifiers."""
        result = flext_web.web.start_app("")
        tests.tm.fail(result)

    @staticmethod
    def test_handle_stop_app_invalid_type() -> None:
        """App lifecycle public API rejects empty app identifiers."""
        result = flext_web.web.stop_app("")
        tests.tm.fail(result)

    @staticmethod
    def test_handlers_execute() -> None:
        """The public facade remains executable."""
        result = flext_web.web.execute()
        tests.tm.ok(result)
        tests.tm.ok(result.value is True)

    @staticmethod
    def test_handlers_validate_business_rules() -> None:
        """Business-rule validation is exposed through the public facade."""
        result = flext_web.web.validate_business_rules()
        tests.tm.ok(result)
        tests.tm.ok(result.value is True)

    def test_handle_start_app(self) -> None:
        """Starting a created app works through the public facade."""
        app_result = flext_web.web.create_app(
            tests.m.Web.AppData(
                name="test-app", host="localhost", port=self._next_port()
            ),
        )
        tests.tm.ok(app_result)
        result = flext_web.web.start_app(app_result.value.id)
        tests.tm.ok(result)
        tests.tm.that(result.value.status, eq="running")

    def test_handle_stop_app(self) -> None:
        """Stopping a running app works through the public facade."""
        app_result = flext_web.web.create_app(
            tests.m.Web.AppData(
                name="test-app", host="localhost", port=self._next_port()
            ),
        )
        tests.tm.ok(app_result)
        start_result = flext_web.web.start_app(app_result.value.id)
        tests.tm.ok(start_result)
        result = flext_web.web.stop_app(start_result.value.id)
        tests.tm.ok(result)
        tests.tm.that(result.value.status, eq="stopped")
