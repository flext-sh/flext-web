"""Unit tests for the flext_web model/typing surface (`m.Web`).

Every test constructs real models through the public `m` facade and asserts
observable behavior or validation outcomes. Empty tests, tautologies
(`result.success or result.failure`, asserting on a local literal), facade-only
type checks, and implementation-line-coupled duplicates are prohibited and absent.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import flext_web
import tests


class TestsFlextWebTypesUnit:
    """Real-behavior tests for the web model surface via `m.Web`."""

    @staticmethod
    def test_model_functionality() -> None:
        """WebRequest and AppResponse carry through their constructed values."""
        request = tests.m.Web.WebRequest(
            url="http://localhost:8080", method=tests.c.Web.Method.GET
        )
        tests.tm.that(request.url, eq="http://localhost:8080")
        tests.tm.that(request.method, eq=tests.c.Web.Method.GET)
        response = tests.m.Web.AppResponse(status_code=200, request_id="test-123")
        tests.tm.that(response.status_code, eq=200)

    @staticmethod
    def test_app_data_functionality() -> None:
        """Entity exposes its fields and derives the running flag from status."""
        app = tests.m.Web.Entity(
            id="test-id",
            name="test-app",
            host="localhost",
            port=8080,
            status="running",
        )
        tests.tm.that(app.id, eq="test-id")
        tests.tm.that(app.name, eq="test-app")
        tests.tm.that(app.host, eq="localhost")
        tests.tm.that(app.port, eq=8080)
        tests.tm.that(app.status, eq="running")
        tests.tm.ok(app.running is True)

    @staticmethod
    def test_request_context_functionality() -> None:
        """AppRequest preserves method, url, headers and query params."""
        request = tests.m.Web.AppRequest(
            url="http://localhost:8080/api/test",
            method=tests.c.Web.Method.GET,
            headers={"Content-Type": "application/json"},
            query_params={"param1": "value1"},
        )
        tests.tm.that(request.method, eq="GET")
        tests.tm.that(request.url, eq="http://localhost:8080/api/test")
        tests.tm.that(request.headers["Content-Type"], eq="application/json")
        tests.tm.that(request.query_params["param1"], eq="value1")

    @staticmethod
    def test_model_creation() -> None:
        """Entity can be created without an explicit status."""
        app = tests.m.Web.Entity(
            id="test-id", name="test-app", host="localhost", port=8080
        )
        tests.tm.that(app.id, eq="test-id")
        tests.tm.that(app.name, eq="test-app")
        tests.tm.that(app.host, eq="localhost")
        tests.tm.that(app.port, eq=8080)

    @staticmethod
    def test_config_validation() -> None:
        """Settings clone applies the overridden Web host and port."""
        settings = flext_web.web.settings.clone(Web={"host": "localhost", "port": 8080})
        tests.tm.that(settings.Web.host, eq="localhost")
        tests.tm.that(settings.Web.port, eq=8080)

    @staticmethod
    def test_create_http_request_invalid_method() -> None:
        """An invalid HTTP method fails with a method-related error."""
        result = tests.m.Web.Request.create_http_request(
            url="http://localhost:8080",
            method="INVALID_METHOD",
        )
        tests.tm.fail(result)
        tests.tm.that(result.error, has="method")

    @staticmethod
    def test_create_http_request_exception_handling() -> None:
        """A negative timeout fails validation."""
        result = tests.m.Web.Request.create_http_request(
            url="http://localhost:8080",
            method="GET",
            headers={},
            body=None,
            timeout=-1.0,
        )
        tests.tm.fail(result)
        error = (result.error or "").lower()
        tests.tm.ok("timeout" in error or "validation" in error)

    @staticmethod
    def test_create_http_response_exception_handling() -> None:
        """A negative elapsed_time fails validation."""
        result = tests.m.Web.Response.create_http_response(
            status_code=200,
            headers={},
            body=None,
            elapsed_time=-1.0,
        )
        tests.tm.fail(result)
        error = (result.error or "").lower()
        tests.tm.ok("elapsed_time" in error or "validation" in error)

    @staticmethod
    def test_create_http_request_all_methods() -> None:
        """Every valid HTTP method yields a request carrying that method."""
        valid_methods = ["GET", "POST", "PUT", "DELETE", "PATCH", "HEAD", "OPTIONS"]
        for method in valid_methods:
            result = tests.m.Web.Request.create_http_request(
                url="http://localhost:8080",
                method=method,
            )
            tests.tm.ok(result)
            tests.tm.that(result.value.method, eq=method)

    @staticmethod
    def test_create_http_request_with_none_headers() -> None:
        """None headers normalize to an empty dict on the created request."""
        result = tests.m.Web.Request.create_http_request(
            url="http://localhost:8080",
            method="GET",
            headers=None,
        )
        tests.tm.ok(result)
        tests.tm.that(result.value.headers, eq={})

    @staticmethod
    def test_create_http_response_with_none_headers() -> None:
        """None headers normalize to an empty dict on the created response."""
        result = tests.m.Web.Response.create_http_response(
            status_code=200, headers=None
        )
        tests.tm.ok(result)
        tests.tm.that(result.value.headers, eq={})
