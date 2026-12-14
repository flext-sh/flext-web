"""Entity service for flext-web.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import uuid
from collections.abc import MutableMapping, Sequence
from typing import override

import flext_web
from flext_web import m, p, s


class FlextWebEntities(s):
    """In-memory entity CRUD support for flext-web."""

    _storage: MutableMapping[str, m.Web.EntityData] = m.PrivateAttr(
        default_factory=dict[str, m.Web.EntityData],
    )

    def create_entity(self, data: p.Web.EntityData) -> p.Result[p.Web.EntityData]:
        """Create an entity with generated identifier.

        Returns:
            The resulting ``p.Result[p.Web.EntityData]``.

        """
        entity_id = str(uuid.uuid4())
        entity = m.Web.EntityData(data={"id": entity_id, **data.data})
        self._storage[entity_id] = entity
        return flext_web.r[p.Web.EntityData].ok(entity)

    @override
    def execute(self) -> p.Result[bool]:
        """Execute the entity namespace service.

        Returns:
            The resulting ``p.Result[bool]``.

        """
        return flext_web.r[bool].ok(value=True)

    def fetch_entity(self, entity_id: str) -> p.Result[p.Web.EntityData]:
        """Fetch an entity by identifier.

        Returns:
            The resulting ``p.Result[p.Web.EntityData]``.

        """
        if not flext_web.u.to_str(entity_id):
            return flext_web.e.fail_validation("entity_id", error="cannot be empty")
        entity = self._storage.get(entity_id)
        if entity is None:
            return flext_web.e.fail_not_found("entity", entity_id)
        return flext_web.r[p.Web.EntityData].ok(entity)

    def list_entities(self) -> p.Result[Sequence[p.Web.EntityData]]:
        """List all registered entities.

        Returns:
            The resulting ``p.Result[Sequence[p.Web.EntityData]]``.

        """
        return flext_web.r[Sequence[p.Web.EntityData]].ok(list(self._storage.values()))


__all__: list[str] = ["FlextWebEntities"]
