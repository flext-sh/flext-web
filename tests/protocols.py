"""Test protocols for flext-web.

Copyright (c) 2025 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Protocol, runtime_checkable

from flext_tests import FlextTestsProtocols

from flext_web import FlextWebProtocols

if TYPE_CHECKING:
    from datetime import date
    from decimal import Decimal
    from pathlib import Path

    from tests import t


class TestsFlextWebProtocols(FlextWebProtocols, FlextTestsProtocols):
    """Test protocols for flext-web."""

    class Tests(FlextTestsProtocols.Tests):
        """Web domain test protocols."""

        @runtime_checkable
        class Transfer(Protocol):
            """Structural request of the transfer operations."""

            @property
            def day(self) -> date:
                """Day of the transfer."""
                ...

            @property
            def level(self) -> str:
                """Level of the transfer."""
                ...

            @property
            def amount(self) -> Decimal:
                """Amount to move."""
                ...

            @property
            def folder(self) -> Path:
                """Folder of the receipt."""
                ...

            @property
            def tags(self) -> t.StrSequence:
                """Labels of the transfer."""
                ...

        @runtime_checkable
        class NightlyTransfer(Protocol):
            """Contract of the overnight request."""

            @property
            def batch(self) -> str:
                """Batch to move."""
                ...


p = TestsFlextWebProtocols
__all__: list[str] = ["TestsFlextWebProtocols", "p"]
