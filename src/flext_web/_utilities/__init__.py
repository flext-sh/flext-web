# AUTO-GENERATED FILE — Regenerate with: make check
"""Flext Web. Utilities package.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from flext_core.lazy import install_lazy_exports

if TYPE_CHECKING:
    from flext_web._utilities.base import FlextWebUtilitiesBase
    from flext_web._utilities.web import FlextWebUtilitiesWeb


_LAZY_IMPORTS: dict[str, str | tuple[str, str]] = {
    "FlextWebUtilitiesBase": ".base",
    "FlextWebUtilitiesWeb": ".web",
}
__all__ = ("FlextWebUtilitiesBase", "FlextWebUtilitiesWeb")

install_lazy_exports(__name__, globals(), _LAZY_IMPORTS)
