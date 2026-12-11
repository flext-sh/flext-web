# AUTO-GENERATED FILE — Regenerate with: make check
"""Flext Web. Constants package.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from flext_core.lazy import install_lazy_exports

if TYPE_CHECKING:
    from flext_web._constants.base import FlextWebConstantsBase
    from flext_web._constants.values import FlextWebConstantsValues


_LAZY_IMPORTS: dict[str, str | tuple[str, str]] = {
    "FlextWebConstantsBase": ".base",
    "FlextWebConstantsValues": ".values",
}
__all__ = ("FlextWebConstantsBase", "FlextWebConstantsValues")

install_lazy_exports(__name__, globals(), _LAZY_IMPORTS)
