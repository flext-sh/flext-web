"""Canonical web service facade for flext-web.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from collections.abc import Sequence
from typing import TYPE_CHECKING, Self, override

import flext_web
from flext_web import c, p
from flext_web.services import FlextWebAuth, FlextWebEntities, FlextWebMonitoring

if TYPE_CHECKING:
    from flext_web import FlextWebSettings, t


class FlextWebServices(FlextWebMonitoring, FlextWebAuth, FlextWebEntities):
    """Public service layer composing the auth, entity and health services."""

    @classmethod
    def create_service(cls, settings: FlextWebSettings | None = None) -> p.Result[Self]:
        """Create a service instance using optional settings overrides.

        Returns:
            The resulting ``p.Result[Self]``.

        """
        instance = cls.with_settings(settings) if settings is not None else cls()
        ok_result: p.Result[Self] = flext_web.r.ok(instance)
        return ok_result

    def dashboard(self) -> p.Result[p.Web.DashboardResponse]:
        """Return dashboard data projected from the protocol runtime state."""
        state = flext_web.u.Web.service_state
        return self.list_apps().map(
            lambda apps: flext_web.m.Web.DashboardResponse(
                total_applications=len(apps),
                running_applications=sum(
                    1 for app in apps if app.status == c.Web.Status.RUNNING.value
                ),
                service_status=self.service_status_label(),
                routes_initialized=state["routes_initialized"],
                middleware_configured=state["middleware_configured"],
                timestamp=flext_web.u.generate_iso_timestamp(),
            ),
        )

    @staticmethod
    def configure_middleware() -> p.Result[bool]:
        """Configure protocol-backed middleware state.

        Returns:
            The resulting ``p.Result[bool]``.

        """
        return flext_web.u.Web.WebService.configure_middleware()

    def create_app(
        self,
        app_data: p.Web.AppData,
    ) -> p.Result[p.Web.ApplicationResponse]:
        """Create an application through the protocol runtime registry.

        Returns:
            The resulting ``p.Result[p.Web.ApplicationResponse]``.

        """
        return flext_web.u.Web.WebAppManager.create_app(
            name=app_data.name,
            port=app_data.port,
            host=app_data.host,
        ).flat_map(self._application_response_from_payload)

    @override
    def execute(self) -> p.Result[bool]:
        """Execute the web service facade.

        Returns:
            The resulting ``p.Result[bool]``.

        """
        return self.validate_business_rules()

    def fetch_app(self, app_id: str) -> p.Result[p.Web.ApplicationResponse]:
        """Return a registered application by identifier.

        Args:
            app_id: Identifier of the application to fetch.

        Returns:
            Ok with the application response, or Fail when the identifier
            is invalid or the application is unknown.

        """
        app_id_result = self._validated_app_id(app_id)
        if app_id_result.failure:
            return flext_web.r[p.Web.ApplicationResponse].fail(app_id_result.error)
        return flext_web.u.Web.WebRepository.fetch_by_id(app_id_result.value).flat_map(
            self._application_response_from_payload,
        )

    @staticmethod
    def initialize_routes() -> p.Result[bool]:
        """Initialize protocol-backed routes state.

        Returns:
            The resulting ``p.Result[bool]``.

        """
        return flext_web.u.Web.WebService.initialize_routes()

    def list_apps(self) -> p.Result[Sequence[p.Web.ApplicationResponse]]:
        """List all registered applications.

        Returns:
            The resulting ``p.Result[Sequence[p.Web.ApplicationResponse]]``.

        """
        return flext_web.u.Web.WebAppManager.list_apps().flat_map(
            self._application_responses_from_payloads,
        )

    def start_app(self, app_id: str) -> p.Result[p.Web.ApplicationResponse]:
        """Start a registered application and project its payload into a model.

        Returns:
            The resulting ``p.Result[p.Web.ApplicationResponse]``.

        """
        app_id_result = self._validated_app_id(app_id)
        if app_id_result.failure:
            return flext_web.r[p.Web.ApplicationResponse].fail(app_id_result.error)
        return flext_web.u.Web.WebAppManager.start_app(app_id_result.value).flat_map(
            self._application_response_from_payload,
        )

    def start_service(
        self,
        host: str | None = None,
        port: int | None = None,
        *,
        debug: bool | None = None,
    ) -> p.Result[bool]:
        """Start the service and ensure a runtime application exists.

        Returns:
            The resulting ``p.Result[bool]``.

        """
        _ = debug
        init_result = self.initialize_routes()
        if init_result.failure:
            return init_result
        middleware_result = self.configure_middleware()
        if middleware_result.failure:
            return middleware_result
        app_result = self._get_or_create_runtime_application(host=host, port=port)
        if app_result.failure:
            return flext_web.r[bool].fail(app_result.error)
        running_app = self.start_app(app_result.value.id)
        if running_app.failure:
            return flext_web.r[bool].fail(running_app.error)
        return flext_web.u.Web.WebService.start_service()

    def stop_app(self, app_id: str) -> p.Result[p.Web.ApplicationResponse]:
        """Stop a registered application and project its payload into a model.

        Returns:
            The resulting ``p.Result[p.Web.ApplicationResponse]``.

        """
        app_id_result = self._validated_app_id(app_id)
        if app_id_result.failure:
            return flext_web.r[p.Web.ApplicationResponse].fail(app_id_result.error)
        return flext_web.u.Web.WebAppManager.stop_app(app_id_result.value).flat_map(
            self._application_response_from_payload,
        )

    def stop_service(self) -> p.Result[bool]:
        """Stop the service and all running applications.

        Returns:
            The resulting ``p.Result[bool]``.

        """
        apps_result = self.list_apps()
        if apps_result.failure:
            return flext_web.r[bool].fail(apps_result.error)
        for app in apps_result.value:
            if app.status == c.Web.Status.RUNNING.value:
                stop_result = self.stop_app(app.id)
                if stop_result.failure:
                    return flext_web.r[bool].fail(stop_result.error)
        return flext_web.u.Web.WebService.stop_service()

    @staticmethod
    def validate_business_rules() -> p.Result[bool]:
        """Validate protocol-backed service state invariants.

        Returns:
            The resulting ``p.Result[bool]``.

        """
        state = flext_web.u.Web.service_state
        if state["service_running"] and not state["routes_initialized"]:
            return flext_web.e.fail_validation(
                "service_state",
                error="running without initialized routes",
            )
        if state["service_running"] and not state["middleware_configured"]:
            return flext_web.e.fail_validation(
                "service_state",
                error="running without configured middleware",
            )
        return flext_web.r[bool].ok(value=True)

    @staticmethod
    def _application_response_from_payload(
        payload: t.Web.ResponseDict,
    ) -> p.Result[p.Web.ApplicationResponse]:
        """Project a protocol payload into the canonical application response model.

        Returns:
            The resulting ``p.Result[p.Web.ApplicationResponse]``.

        """
        created_at_raw = payload.get("created_at")
        created_at = (
            created_at_raw
            if isinstance(created_at_raw, str)
            else flext_web.u.generate_iso_timestamp()
        )
        response_payload = {
            "id": payload.get("id"),
            "name": payload.get("name"),
            "host": payload.get("host"),
            "port": payload.get("port"),
            "status": payload.get("status"),
            "created_at": created_at,
        }
        try:
            response = flext_web.m.Web.ApplicationResponse.model_validate(
                response_payload
            )
        except c.ValidationError as exc:
            return flext_web.r[p.Web.ApplicationResponse].fail(
                f"Invalid application payload: {exc}",
                exception=exc,
            )
        return flext_web.r[p.Web.ApplicationResponse].ok(response)

    def _application_responses_from_payloads(
        self,
        payloads: Sequence[t.Web.ResponseDict],
    ) -> p.Result[Sequence[p.Web.ApplicationResponse]]:
        """Project a sequence of payloads into response models.

        Returns:
            The resulting ``p.Result[Sequence[p.Web.ApplicationResponse]]``.

        """
        responses: list[p.Web.ApplicationResponse] = []
        for payload in payloads:
            response_result = self._application_response_from_payload(payload)
            if response_result.failure:
                return flext_web.r[Sequence[p.Web.ApplicationResponse]].fail(
                    response_result.error,
                )
            responses.append(response_result.value)
        return flext_web.r[Sequence[p.Web.ApplicationResponse]].ok(responses)

    @staticmethod
    def _validated_app_id(app_id: str) -> p.Result[str]:
        """Validate app_id and return the normalized identifier.

        Returns:
            The resulting ``p.Result[str]``.

        """
        normalized_app_id = flext_web.u.to_str(app_id)
        if not normalized_app_id:
            return flext_web.e.fail_validation("app_id", error="cannot be empty")
        return flext_web.r[str].ok(normalized_app_id)

    def _get_or_create_runtime_application(
        self,
        host: str | None,
        port: int | None,
    ) -> p.Result[p.Web.ApplicationResponse]:
        """Return the configured runtime application, creating it when needed."""
        target_name = flext_web.settings.Web.app_name
        target_host = host if host is not None else flext_web.settings.Web.host
        target_port = port if port is not None else flext_web.settings.Web.port
        apps_result = self.list_apps()
        if apps_result.failure:
            return flext_web.r[p.Web.ApplicationResponse].fail(apps_result.error)
        for app in apps_result.value:
            if (
                app.name == target_name
                and app.host == target_host
                and app.port == target_port
            ):
                return flext_web.r[p.Web.ApplicationResponse].ok(app)
        return self.create_app(
            flext_web.m.Web.AppData(
                name=target_name, host=target_host, port=target_port
            ),
        )


__all__: list[str] = ["FlextWebServices"]
