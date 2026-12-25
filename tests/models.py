"""Test models for flext-web.

Copyright (c) 2025 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from pathlib import Path

from flext_tests import FlextTestsModels

from flext_web import FlextWebModels
from tests import c


class TestsFlextWebModels(FlextWebModels, FlextTestsModels):
    """Test models for flext-web."""

    class Tests(FlextTestsModels.Tests):
        """Web domain test models."""

        class Transfer(FlextWebModels.ContractModel):
            """Strict request whose fields a transport can only carry as text."""

            model_config = FlextWebModels.ConfigDict(strict=True)

            day: date = FlextWebModels.Field(description="Day of the transfer.")
            level: c.Tests.TransferLevel = FlextWebModels.Field(
                description="Level of the transfer."
            )
            amount: Decimal = FlextWebModels.Field(description="Amount to move.")
            folder: Path = FlextWebModels.Field(description="Folder of the receipt.")
            tags: tuple[str, ...] = FlextWebModels.Field(
                default=(), description="Labels of the transfer."
            )


m = TestsFlextWebModels
__all__: list[str] = ["TestsFlextWebModels", "m"]
