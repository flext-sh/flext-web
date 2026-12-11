# AUTO-GENERATED FILE — Regenerate with: make check
"""Flext Web. Models. Web package.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from flext_core.lazy import install_lazy_exports

if TYPE_CHECKING:
    from flext_web._models._web.message import FlextWebModelsWebMessage
    from flext_web._models._web.request import FlextWebModelsWebRequest


_LAZY_IMPORTS: dict[str, str | tuple[str, str]] = {
    "FlextWebModelsWebMessage": ".message",
    "FlextWebModelsWebRequest": ".request",
}
__all__ = ("FlextWebModelsWebMessage", "FlextWebModelsWebRequest")

install_lazy_exports(__name__, globals(), _LAZY_IMPORTS)
