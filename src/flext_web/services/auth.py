"""Authentication service for flext-web.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import secrets
from typing import override

import flext_web
from flext_web import p, s


class FlextWebAuth(s):
    """Authentication operations for the public web facade."""

    def authenticate(
        self,
        credentials: p.Web.Credentials,
    ) -> p.Result[p.Web.AuthResponse]:
        """Authenticate against the settings SSOT; fail loud when unconfigured.

        Returns:
            The resulting ``p.Result[p.Web.AuthResponse]``.

        """
        expected_username = self.settings.Web.auth_username
        expected_password = self.settings.Web.auth_password
        if not expected_username or not expected_password:
            return flext_web.e.fail_auth(
                "credentials",
                credentials.username,
                options=flext_web.m.ExceptionFactoryOptions(
                    error="authentication provider is not configured",
                ),
            )
        if not (
            secrets.compare_digest(credentials.username, expected_username)
            and secrets.compare_digest(credentials.password, expected_password)
        ):
            return flext_web.e.fail_auth(
                "password",
                credentials.username,
                options=flext_web.m.ExceptionFactoryOptions(
                    error="invalid credentials"
                ),
            )
        auth_response = flext_web.m.Web.AuthResponse(
            token=secrets.token_urlsafe(32),
            user_id=credentials.username,
            authenticated=True,
        )
        return flext_web.r[p.Web.AuthResponse].ok(auth_response)

    @override
    def execute(self) -> p.Result[bool]:
        """Execute the auth namespace service.

        Returns:
            The resulting ``p.Result[bool]``.

        """
        return flext_web.r[bool].ok(value=True)

    @staticmethod
    def logout() -> p.Result[p.Web.EntityData]:
        """Return a successful logout payload."""
        return flext_web.r[p.Web.EntityData].ok(
            flext_web.m.Web.EntityData(data={"success": True})
        )

    @staticmethod
    def register_user(user_data: p.Web.UserData) -> p.Result[p.Web.UserResponse]:
        """Register a user with explicit domain validation.

        Returns:
            The resulting ``p.Result[p.Web.UserResponse]``.

        """
        if user_data.username.isdigit():
            return flext_web.e.fail_validation(
                "username", error="cannot be numeric-only"
            )
        user_response = flext_web.m.Web.UserResponse(
            id=f"user_{user_data.username}",
            username=user_data.username,
            email=user_data.email,
            created=True,
        )
        return flext_web.r[p.Web.UserResponse].ok(user_response)


__all__: list[str] = ["FlextWebAuth"]
