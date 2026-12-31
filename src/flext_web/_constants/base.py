"""Base constants for flext-web.

Copyright (c) 2025 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from http import HTTPStatus
from types import MappingProxyType
from typing import TYPE_CHECKING

from flext_cli import c

if TYPE_CHECKING:
    from collections.abc import Mapping
    from typing import ClassVar


class FlextWebConstantsBase:
    """Base constants for flext-web."""

    VALIDATION_NAME_LENGTH_RANGE: ClassVar[tuple[int, int]] = (3, 100)
    SECURITY_MAX_DESCRIPTION_LENGTH: ClassVar[int] = 500
    API_DOCS_URL: ClassVar[str] = "/docs"
    API_REDOC_URL: ClassVar[str] = "/redoc"
    API_OPENAPI_URL: ClassVar[str] = "/openapi.json"
    API_DEFAULT_DESCRIPTION: ClassVar[str] = "Generic HTTP Service"
    OPERATIONS_PATH: ClassVar[str] = "/operations"
    OPERATION_BODY_NOT_JSON: ClassVar[str] = "The request body is not a JSON object"
    OPERATION_POLICY_UNSUPPORTED: ClassVar[str] = (
        "HTTP cannot honour the job mode or the change ticket of: {names}"
    )
    OPERATION_FAILURE_STATUS: ClassVar[Mapping[str, HTTPStatus]] = MappingProxyType({
        c.ErrorCode.VALIDATION_ERROR: HTTPStatus.UNPROCESSABLE_ENTITY,
        c.ErrorCode.AUTHENTICATION_ERROR: HTTPStatus.UNAUTHORIZED,
        c.ErrorCode.AUTHORIZATION_ERROR: HTTPStatus.FORBIDDEN,
        c.ErrorCode.PERMISSION_ERROR: HTTPStatus.FORBIDDEN,
        c.ErrorCode.NOT_FOUND: HTTPStatus.NOT_FOUND,
        c.ErrorCode.NOT_FOUND_ERROR: HTTPStatus.NOT_FOUND,
        c.ErrorCode.RESOURCE_NOT_FOUND: HTTPStatus.NOT_FOUND,
        c.ErrorCode.ALREADY_EXISTS: HTTPStatus.CONFLICT,
        c.ErrorCode.BUSINESS_RULE_ERROR: HTTPStatus.CONFLICT,
        c.ErrorCode.BUSINESS_RULE_VIOLATION: HTTPStatus.CONFLICT,
        c.ErrorCode.CONNECTION_ERROR: HTTPStatus.SERVICE_UNAVAILABLE,
        c.ErrorCode.EXTERNAL_SERVICE_ERROR: HTTPStatus.SERVICE_UNAVAILABLE,
        c.ErrorCode.TIMEOUT_ERROR: HTTPStatus.GATEWAY_TIMEOUT,
    })
    """Answer of the HTTP transport to each failure code; any other code is a 500."""


__all__: list[str] = ["FlextWebConstantsBase"]
