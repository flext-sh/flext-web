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


__all__: tuple[str, ...] = ("FlextWebConstantsBase", "FlextWebConstantsValues")

install_lazy_exports(
    __name__,
    globals(),
    {"FlextWebConstantsBase": ".base", "FlextWebConstantsValues": ".values"},
    public_exports=__all__,
    deferred_members=(
        "FlextWebConstantsBase",
        "FlextWebConstantsValues",
    ),
)
