"""FlextWebConfig — frozen config singleton for flext-web (ADR-005 §7).

Model-less: business rules live in ``config/*.yaml`` under the ``Web:`` key and
are exposed through the open ``config.Web`` namespace (``extra="allow"``), with
no per-domain model. Access is ``config.Web.<domain>[<key>...]``.

Copyright (c) 2025 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import Annotated

from flext_cli import FlextCliConfig
from flext_core import FlextSettings, m

from flext_web._models import FlextWebModelsNamespace


class FlextWebConfig(FlextSettings, FlextCliConfig):
    """Web config auto-loaded model-less from ``config/*.yaml``.

    MRO carries ``FlextSettings`` FIRST (ENFORCE-042); the class stays a frozen,
    YAML-validated config singleton.
    """

    Web: Annotated[
        FlextWebModelsNamespace.ConfigNamespace,
        m.Field(description="Open namespace exposing ``config/*.yaml`` under ``Web``."),
    ] = FlextWebModelsNamespace.ConfigNamespace()


config: FlextWebConfig
"""The process-wide frozen config singleton; resolved on first read."""


def __getattr__(name: str) -> FlextWebConfig:
    """Resolve the config singleton only when it is read.

    Returns:
        The validated process-wide singleton.

    Raises:
        AttributeError: For any other name.

    """
    if name == "config":
        return FlextWebConfig.fetch_global()
    raise AttributeError(name)


__all__: list[str] = ["FlextWebConfig", "config"]
