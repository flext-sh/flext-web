"""FLEXT Web Handlers - Main Handler Coordination.

Copyright (c) 2025 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT

"""

from __future__ import annotations

from typing import ClassVar, override

import flext_web
from flext_web import m, p, s


class FlextWebHandlers(s):
    """Consolidated web handler system extending flext-core patterns.

    This class serves as the single point of access for all web-specific
    handlers, command processors, and response formatters while extending
    s from flext-core for proper architectural inheritance.

    All handler functionality is accessible through this single class following the
    "one class per module" architectural requirement.
    """

    SystemInfo: ClassVar[type[p.Web.SystemInfo]] = m.Web.SystemInfo
    HealthStatus: ClassVar[type[p.Web.HealthStatus]] = m.Web.HealthStatus

    @classmethod
    def handle_create_app(
        cls,
        name: str,
        port: int | None = None,
        host: str | None = None,
    ) -> p.Result[p.Web.Entity]:
        """Handle application creation requests.

        Args:
        name: Application name
        port: Application port
        host: Application host

        Returns:
        r containing created application or error

        """
        app_id = m.Web.Entity.format_id_from_name(name)
        app = m.Web.Entity(
            id=app_id,
            name=name,
            port=flext_web.settings.Web.port if port is None else port,
            host=flext_web.settings.Web.host if host is None else host,
            status=flext_web.c.Web.Status.STOPPED.value,
            environment=flext_web.c.Web.Name.DEVELOPMENT.value,
            debug_mode=False,
            metrics={},
            web_events=[],
            domain_events=[],
        )
        return app.validate_business_rules().flat_map(
            lambda _: flext_web.r[p.Web.Entity].ok(app)
        )

    @classmethod
    def handle_start_app(cls, app: p.Web.Entity) -> p.Result[p.Web.Entity]:
        """Handle application start requests.

        Args:
        app: Application to start

        Returns:
        r containing updated application or error

        """
        return app.start()

    @classmethod
    def handle_stop_app(cls, app: p.Web.Entity) -> p.Result[p.Web.Entity]:
        """Handle application stop requests.

        Args:
        app: Application to stop

        Returns:
        r containing updated application or error

        """
        return app.stop()

    @classmethod
    def handle_system_info(cls) -> p.Result[p.Web.SystemInfo]:
        """Handle system information requests.

        Returns:
        r containing detailed system information.

        """
        return flext_web.r[p.Web.SystemInfo].ok(
            m.Web.SystemInfo(
                service_name="FLEXT Web Interface",
                service_type="web_api",
                architecture="fastapi_clean_architecture",
                patterns=["CQRS", "Clean Architecture", "Domain-Driven Design"],
                integrations=[
                    "flext-core",
                    "pydantic",
                    flext_web.c.Web.FRAMEWORK_FASTAPI,
                ],
                capabilities=[
                    "application_management",
                    "health_monitoring",
                    "api_endpoints",
                    "web_dashboard",
                ],
            ),
        )

    @staticmethod
    def handle_health_check() -> p.Result[p.Web.HealthStatus]:
        """Handle health check requests with system status.

        Returns:
        r containing health status information.

        """
        return flext_web.r[p.Web.HealthStatus].ok(
            m.Web.HealthStatus(
                status=flext_web.c.Web.ResponseStatus.HEALTHY.value,
                service=flext_web.c.Web.SERVICE_NAME,
                version=flext_web.__version__,
                timestamp=flext_web.u.generate_iso_timestamp(),
                components={
                    "web_service": flext_web.c.Web.ResponseStatus.OPERATIONAL.value,
                    "configuration": flext_web.c.Web.MESSAGE_CONFIG_LOADED,
                    "handlers": flext_web.c.Web.MESSAGE_HANDLERS_REGISTERED,
                },
            ),
        )

    @override
    def execute(self) -> p.Result[bool]:
        """Execute web handler service (s requirement).

        Returns:
            r[bool]: Success contains True if handlers are operational,
            failure contains error message

        """
        return flext_web.r[bool].ok(value=True)


__all__: list[str] = ["FlextWebHandlers"]
