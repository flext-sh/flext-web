"""Unit tests for flext_web.__main__.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import flext_web
import tests


class TestsFlextWebMain:
    """Tests for the CLI entry point."""

    @staticmethod
    def test_main_help_returns_zero() -> None:
        """The CLI ``--help`` must exit with status zero through the facade."""
        return_code = flext_web.main(["--help"])
        tests.tm.that(return_code, eq=0)

    @staticmethod
    def test_run_command_help_returns_zero() -> None:
        """The ``run --help`` subcommand must exit with status zero."""
        return_code = flext_web.main(["run", "--help"])
        tests.tm.that(return_code, eq=0)

    @staticmethod
    def test_run_command_execute() -> None:
        """The run command model executes and delegates to the web facade."""
        cmd = flext_web.FlextWebCli.Run(host="127.0.0.1", port=0, no_debug=True)
        result = cmd.execute()
        tests.tm.fail(result)
        tests.tm.that(result.error, none=False)
