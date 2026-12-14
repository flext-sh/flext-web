"""Canonical facade usage for flext-web application lifecycle operations.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from collections.abc import Sequence

import examples
import flext_web
from examples import p


class FlextWebExamplesApiUsage:
    """FlextWeb example facade for the application lifecycle demonstration."""

    @staticmethod
    def _allocate_demo_port(*reserved_ports: int) -> int:
        """Return a deterministic demo port without reusing reserved ports."""
        apps_result = flext_web.web.list_apps()
        used_ports: set[int] = (
            {app.port for app in apps_result.value} if apps_result.success else set()
        )
        used_ports.update(reserved_ports)
        candidate = 18080
        while candidate in used_ports:
            candidate += 1
        return candidate

    @staticmethod
    def check_service_health() -> p.Result[p.Web.HealthResponse]:
        """Return structured health information through the public facade."""
        health_result: p.Result[p.Web.HealthResponse] = flext_web.web.health_status()
        return health_result

    @staticmethod
    def create_application(
        name: str,
        port: int,
        host: str = "127.0.0.1",
    ) -> p.Result[p.Web.ApplicationResponse]:
        """Create an application through the canonical `web` facade.

        Returns:
            The resulting ``p.Result[p.Web.ApplicationResponse]``.

        """
        create_result: p.Result[p.Web.ApplicationResponse] = flext_web.web.create_app(
            examples.m.Web.AppData(name=name, host=host, port=port),
        )
        return create_result

    @staticmethod
    def start_application(app_id: str) -> p.Result[p.Web.ApplicationResponse]:
        """Start an application through the canonical `web` facade.

        Returns:
            The resulting ``p.Result[p.Web.ApplicationResponse]``.

        """
        start_result: p.Result[p.Web.ApplicationResponse] = flext_web.web.start_app(
            app_id
        )
        return start_result

    @staticmethod
    def fetch_application_status(
        app_id: str,
    ) -> p.Result[p.Web.ApplicationResponse]:
        """Load a single application projection through the canonical `web` facade.

        Returns:
            The resulting ``p.Result[p.Web.ApplicationResponse]``.

        """
        fetch_result: p.Result[p.Web.ApplicationResponse] = flext_web.web.fetch_app(
            app_id
        )
        return fetch_result

    @staticmethod
    def stop_application(app_id: str) -> p.Result[p.Web.ApplicationResponse]:
        """Stop an application through the canonical `web` facade.

        Returns:
            The resulting ``p.Result[p.Web.ApplicationResponse]``.

        """
        stop_result: p.Result[p.Web.ApplicationResponse] = flext_web.web.stop_app(
            app_id
        )
        return stop_result

    @staticmethod
    def list_applications() -> p.Result[Sequence[p.Web.ApplicationResponse]]:
        """List application projections through the canonical `web` facade.

        Returns:
            The resulting ``p.Result[Sequence[p.Web.ApplicationResponse]]``.

        """
        list_result: p.Result[Sequence[p.Web.ApplicationResponse]] = (
            flext_web.web.list_apps()
        )
        return list_result

    def demo_application_lifecycle(
        self,
    ) -> p.Result[Sequence[p.Web.ApplicationResponse]]:
        """Demonstrate the canonical public lifecycle flow for flext-web.

        Returns:
            The resulting ``p.Result[Sequence[p.Web.ApplicationResponse]]``.

        """
        first_port = self._allocate_demo_port()
        second_port = self._allocate_demo_port(first_port)
        app_data: tuple[p.Web.AppData, ...] = (
            examples.m.Web.AppData(
                name="web-service", host="127.0.0.1", port=first_port
            ),
            examples.m.Web.AppData(
                name="api-gateway", host="127.0.0.1", port=second_port
            ),
        )
        return (
            examples.r
            .traverse(app_data, flext_web.web.create_app)
            .flat_map(self._start_all)
            .flat_map(lambda created: flext_web.web.list_apps().map(lambda _: created))
            .flat_map(self._stop_all)
            .flat_map(
                lambda created: examples.r.traverse(
                    created, lambda app: flext_web.web.fetch_app(app.id)
                ),
            )
        )

    @staticmethod
    def _start_all(
        created: Sequence[p.Web.ApplicationResponse],
    ) -> p.Result[Sequence[p.Web.ApplicationResponse]]:
        """Start every created application, preserving the created projection.

        Returns:
            The resulting ``p.Result[Sequence[p.Web.ApplicationResponse]]``.

        """
        return examples.r.traverse(
            created, lambda app: flext_web.web.start_app(app.id)
        ).map(
            lambda _: created,
        )

    @staticmethod
    def _stop_all(
        created: Sequence[p.Web.ApplicationResponse],
    ) -> p.Result[Sequence[p.Web.ApplicationResponse]]:
        """Stop every created application, preserving the created projection.

        Returns:
            The resulting ``p.Result[Sequence[p.Web.ApplicationResponse]]``.

        """
        return examples.r.traverse(
            created, lambda app: flext_web.web.stop_app(app.id)
        ).map(
            lambda _: created,
        )

    def main(self) -> None:
        """Run the facade lifecycle demonstration."""
        _ = self.demo_application_lifecycle()


if __name__ == "__main__":
    FlextWebExamplesApiUsage().main()

__all__: list[str] = ["FlextWebExamplesApiUsage"]
