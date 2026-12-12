# AUTO-GENERATED FILE — Regenerate with: make check
"""Flext Web. Typings package.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from flext_core.lazy import install_lazy_exports

if TYPE_CHECKING:
    from flext_web._typings.base import FlextWebTypingsBase
    from flext_web._typings.web import FlextWebTypingsWeb


_LAZY_IMPORTS: dict[str, str | tuple[str, str]] = {
    "FlextWebTypingsBase": ".base",
    "FlextWebTypingsWeb": ".web",
}
__all__ = ("FlextWebTypingsBase", "FlextWebTypingsWeb")

install_lazy_exports(__name__, globals(), _LAZY_IMPORTS)
