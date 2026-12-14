"""Health and metrics services for flext-web.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import override

import flext_web
from flext_web import p, s


class FlextWebHealth(s):
    """Health and metrics access backed by protocol runtime state."""

    @override
    def execute(self) -> p.Result[bool]:
        """Execute the health namespace service.

        Returns:
            The resulting ``p.Result[bool]``.

        """
        return flext_web.r[bool].ok(value=True)

    @staticmethod
    def dashboard_metrics() -> p.Result[p.Web.MetricsResponse]:
        """Return metrics projected from the protocol runtime registry."""
        metrics = flext_web.u.Web.WebMonitoring.web_metrics()
        components = list(metrics.keys()) or [
            "requests",
            "errors",
            "avg_response_time_ms",
        ]
        return flext_web.r[p.Web.MetricsResponse].ok(
            flext_web.m.Web.MetricsResponse(
                service_status=FlextWebHealth.service_status_label(),
                components=components,
            ),
        )

    @staticmethod
    def health_status() -> p.Result[p.Web.HealthResponse]:
        """Return health status from the protocol runtime registry."""
        payload = flext_web.u.Web.WebMonitoring.web_health_status()
        service_value = payload.get("service")
        status_value = payload.get("status")
        if not isinstance(service_value, str) or not isinstance(status_value, str):
            return flext_web.r[p.Web.HealthResponse].fail(
                "Health monitoring payload is incomplete",
            )
        return flext_web.r[p.Web.HealthResponse].ok(
            flext_web.m.Web.HealthResponse(
                status=status_value,
                service=service_value,
                timestamp=flext_web.u.generate_iso_timestamp(),
            ),
        )

    @staticmethod
    def service_status_label() -> str:
        """Return the canonical service status label from runtime state."""
        if flext_web.u.Web.service_state["service_running"]:
            operational_label: str = flext_web.c.Web.ResponseStatus.OPERATIONAL.value
            return operational_label
        stopped_label: str = flext_web.c.Web.Status.STOPPED.value
        return stopped_label


__all__: list[str] = ["FlextWebHealth"]
