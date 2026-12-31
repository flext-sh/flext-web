"""CLI facade for flext-web.

Copyright (c) 2025 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import sys
from collections.abc import MutableMapping
from typing import TYPE_CHECKING, Annotated, override

import flext_cli
import uvicorn

import flext_web
from flext_web import m, p, s

if TYPE_CHECKING:
    from collections.abc import Sequence


class FlextWebCli:
    """CLI composition root for the flext-web service launcher."""

    class Run(s):
        """Pydantic-driven run command for the flext-web service."""

        host: Annotated[
            str | None,
            m.Field(default=None, description="Bind host (overrides settings)."),
        ] = None
        port: Annotated[
            int | None,
            m.Field(default=None, description="Bind port (overrides settings)."),
        ] = None
        debug: Annotated[
            bool,
            m.Field(default=False, description="Enable debug mode."),
        ] = False
        no_debug: Annotated[
            bool,
            m.Field(default=False, description="Force disable debug mode."),
        ] = False

        @override
        def execute(self) -> p.Result[bool]:
            """Apply CLI overrides and start the public web facade.

            Returns:
                The resulting ``p.Result[bool]``.

            """
            debug_value = False if self.no_debug else self.debug
            web_overrides: MutableMapping[str, str | int] = {}
            if self.host is not None:
                web_overrides["host"] = self.host
            if self.port is not None:
                web_overrides["port"] = self.port
            settings_result = flext_web.r[
                flext_web.FlextWebSettings
            ].create_from_callable(
                lambda: flext_web.settings.clone(Web=web_overrides, debug=debug_value),
            )
            if settings_result.failure:
                return flext_web.r[bool].fail(settings_result.error)
            web_settings = settings_result.value
            service_result = flext_web.web.create_service(web_settings)
            if service_result.failure:
                return flext_web.r[bool].fail(service_result.error)
            started = service_result.value.start_service(
                host=web_settings.Web.host,
                port=web_settings.Web.port,
                debug=debug_value,
            )
            if started.failure:
                return started
            application = service_result.value.create_fastapi_app()
            if application.failure:
                return flext_web.r[bool].from_failure(application)
            uvicorn.run(
                application.value,
                host=web_settings.Web.host,
                port=web_settings.Web.port,
                log_level=web_settings.log_level.lower(),
                ssl_keyfile=(
                    web_settings.Web.ssl_key_path
                    if web_settings.Web.ssl_enabled
                    else None
                ),
                ssl_certfile=(
                    web_settings.Web.ssl_cert_path
                    if web_settings.Web.ssl_enabled
                    else None
                ),
            )
            return service_result.value.stop_service()

    @classmethod
    def build_app(cls) -> p.Cli.Application:
        """Build the CLI application with the canonical result routes.

        Returns:
            The resulting ``cli_p.Cli.Application``.

        """
        app = flext_cli.cli.create_app_with_common_params(
            name="flext-web",
            help_text="flext-web HTTP service launcher.",
        )
        flext_cli.cli.register_result_routes(
            app,
            [
                m.Cli.ResultCommandRoute(
                    name="run",
                    help_text="Start the flext-web service.",
                    model_cls=cls.Run,
                    handler=cls.execute_run_command,
                ),
            ],
        )
        return app

    @staticmethod
    def execute_run_command(params: FlextWebCli.Run) -> p.Result[bool]:
        """Execute the typed run command for the CLI route.

        Returns:
            The resulting ``p.Result[bool]``.

        """
        return params.execute()


def main(argv: Sequence[str] | None = None) -> int:
    """Return the process exit code for the flext-web console entry point.

    Bare invocation renders the help panel and succeeds, matching the fleet
    console-script contract.
    """
    args = list(argv) if argv is not None else sys.argv[1:]
    app = FlextWebCli.build_app()
    outcome = flext_cli.cli.execute_app(
        app,
        prog_name="flext-web",
        args=args or ["--help"],
    )
    return flext_cli.cli.finalize_result(outcome)


__all__: list[str] = ["FlextWebCli", "main"]
