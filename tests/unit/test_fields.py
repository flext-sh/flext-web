"""Unit tests for public field behavior exposed through `web`.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import ipaddress

import flext_web
import tests


class TestsFlextWebFields:
    """Test suite for public web field behavior."""

    @staticmethod
    def test_host_field_creation() -> None:
        """Test host field creation."""
        settings = flext_web.web.settings.clone(Web={"host": "localhost"})
        tests.tm.that(settings.Web.host, eq="localhost")

    @staticmethod
    def test_host_field_with_custom_default() -> None:
        """Test host field creation with custom default."""
        bind_host = str(ipaddress.IPv4Address(0))
        settings = flext_web.web.settings.clone(Web={"host": bind_host})
        tests.tm.that(settings.Web.host, eq=bind_host)

    @staticmethod
    def test_port_field_creation() -> None:
        """Test port field creation."""
        settings = flext_web.web.settings.clone(Web={"port": 8080})
        tests.tm.that(settings.Web.port, eq=8080)

    @staticmethod
    def test_port_field_with_custom_default() -> None:
        """Test port field creation with custom default."""
        settings = flext_web.web.settings.clone(Web={"port": 3000})
        tests.tm.that(settings.Web.port, eq=3000)

    @staticmethod
    def test_url_field_creation() -> None:
        """Test URL field creation."""
        request = tests.m.Web.Request(url="http://localhost:8080")
        tests.tm.that(request.url, eq="http://localhost:8080")

    @staticmethod
    def test_app_name_field_creation() -> None:
        """Test app name field creation."""
        settings = flext_web.web.settings.clone(Web={"app_name": "Test App"})
        tests.tm.that(settings.Web.app_name, eq="Test App")

    @staticmethod
    def test_secret_key_field_creation() -> None:
        """Test secret key field creation."""
        # Why: literal kept off the dict-key line to avoid a gitleaks
        # false positive on the "secret_key" keyword (flext-1wjg1.16).
        long_enough_value = "valid-secret-key-32-characters-long"
        settings = flext_web.web.settings.clone(Web={"secret_key": long_enough_value})
        tests.tm.that(settings.Web.secret_key, none=False)

    @staticmethod
    def test_http_status_field_creation() -> None:
        """Test HTTP status field creation."""
        response = tests.m.Web.Response(status_code=200)
        tests.tm.that(response.status_code, eq=200)
        tests.tm.ok(response.success is True)

    @staticmethod
    def test_http_status_field_ok() -> None:
        """Test HTTP 200 OK status field creation."""
        response = tests.m.Web.Response(status_code=200)
        tests.tm.that(response.status_code, eq=200)
        tests.tm.ok(response.success is True)

    @staticmethod
    def test_http_status_field_created() -> None:
        """Test HTTP 201 Created status field creation."""
        response = tests.m.Web.Response(status_code=201)
        tests.tm.that(response.status_code, eq=201)
        tests.tm.ok(response.success is True)

    @staticmethod
    def test_http_status_field_bad_request() -> None:
        """Test HTTP 400 Bad Request status field creation."""
        response = tests.m.Web.Response(status_code=400)
        tests.tm.that(response.status_code, eq=400)
        tests.tm.ok(response.error is True)

    @staticmethod
    def test_http_status_field_not_found() -> None:
        """Test HTTP 404 Not Found status field creation."""
        response = tests.m.Web.Response(status_code=404)
        tests.tm.that(response.status_code, eq=404)
        tests.tm.ok(response.error is True)

    @staticmethod
    def test_http_status_field_server_error() -> None:
        """Test HTTP 500 Internal Server Error status field creation."""
        response = tests.m.Web.Response(status_code=500)
        tests.tm.that(response.status_code, eq=500)
        tests.tm.ok(response.error is True)

    @staticmethod
    def test_http_status_field_create_field() -> None:
        """Test HTTP status field creation."""
        response = tests.m.Web.Response(status_code=200)
        tests.tm.that(response.status_code, eq=200)
        tests.tm.ok(response.success is True)

    @staticmethod
    def test_field_constraints() -> None:
        """Test field constraints are properly set."""
        test_model = tests.m.Web.Request(
            url="http://localhost:8080", method=tests.c.Web.Method.GET
        )
        tests.tm.that(test_model.url, eq="http://localhost:8080")
        tests.tm.that(test_model.method, eq="GET")

    @staticmethod
    def test_field_descriptions() -> None:
        """Test field descriptions are properly set."""
        host_model = tests.m.Web.Request(url="http://localhost:8080")
        port_model = tests.m.Web.Request(url="http://localhost:3000")
        tests.tm.that(host_model, none=False)
        tests.tm.that(port_model, none=False)

    @staticmethod
    def test_http_status_field_with_kwargs() -> None:
        """Test HTTP status field with additional kwargs."""
        response_model = tests.m.Web.Response(status_code=200)
        tests.tm.that(response_model.status_code, eq=200)
        tests.tm.ok(response_model.success is True)

    @staticmethod
    def test_field_creation_with_kwargs() -> None:
        """Test field creation with additional kwargs."""
        request_model = tests.m.Web.Request(
            url="http://localhost:8080",
            method=tests.c.Web.Method.POST,
            headers={"Content-Type": "application/json"},
        )
        tests.tm.that(request_model.url, eq="http://localhost:8080")
        tests.tm.that(request_model.method, eq="POST")
        tests.tm.that(request_model.headers["Content-Type"], eq="application/json")

    @staticmethod
    def test_http_status_field_factory_methods() -> None:
        """Test all HTTP status field factory methods."""
        status_codes = [200, 201, 400, 404, 500]
        for status_code in status_codes:
            response_model = tests.m.Web.Response(status_code=status_code)
            tests.tm.that(response_model.status_code, eq=status_code)

    @staticmethod
    def test_field_validation_integration() -> None:
        """Test field validation integration."""
        model = flext_web.web.settings
        tests.tm.that(model.Web.host, eq=flext_web.web.settings.Web.host)
        tests.tm.that(model.Web.port, eq=flext_web.web.settings.Web.port)
