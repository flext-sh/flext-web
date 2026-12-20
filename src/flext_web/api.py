"""Public MRO facade for flext-web.

This module exposes the canonical public interface: one facade class and one
shared alias instance.

Copyright (c) 2025 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from flext_web.services import FlextWebApp, FlextWebHandlers, FlextWebServices


class FlextWeb(FlextWebApp, FlextWebServices, FlextWebHandlers):
    """Canonical public facade composed via MRO."""


web: FlextWeb
"""The process-wide web facade singleton; resolved on first read."""


def __getattr__(name: str) -> FlextWeb:
    """Resolve the web singleton only when it is read.

    Returns:
        The validated process-wide singleton.

    Raises:
        AttributeError: For any other name.

    """
    if name == "web":
        return FlextWeb.fetch_global()
    raise AttributeError(name)


__all__: list[str] = ["FlextWeb", "web"]
