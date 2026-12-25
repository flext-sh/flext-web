"""Unit tests for flext_web.__main__.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import sys

from flext_infra import FlextInfraTestRunner

from tests import FlextWebCli, m, main, tm, u


class TestsFlextWebMain:
    """Tests for the CLI entry point."""

    @staticmethod
    def test_main_help_returns_zero() -> None:
        """The CLI ``--help`` must exit with status zero through the facade."""
        return_code = main(["--help"])
        tm.that(return_code, eq=0)

    @staticmethod
    @FlextInfraTestRunner.nodes.mark.slow
    def test_help_needs_no_valid_settings() -> None:
        """A fresh process prints the help before it validates any setting."""
        with u.Tests.env_vars_context({"FLEXT_WEB_WEB__PORT": "-1"}):
            output = tm.ok(
                u.Cli.run(
                    [sys.executable, "-m", "flext_web", "--help"], m.Cli.RunRequest()
                )
            )
        tm.that(output.exit_code, eq=0)

    @staticmethod
    def test_run_command_help_returns_zero() -> None:
        """The ``run --help`` subcommand must exit with status zero."""
        return_code = main(["run", "--help"])
        tm.that(return_code, eq=0)

    @staticmethod
    def test_run_command_execute() -> None:
        """The run command model executes and delegates to the web facade."""
        cmd = FlextWebCli.Run(host="127.0.0.1", port=0, no_debug=True)
        result = cmd.execute()
        tm.fail(result)
        tm.that(result.error, none=False)
