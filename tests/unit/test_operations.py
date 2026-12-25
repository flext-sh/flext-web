"""Behavior of ``web.application`` through a real ASGI client (ADR-041).

Every request crosses the published application: admission, input, execution and the
answer to each failure. The authorizer is a port, so the tests inject their own.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from http import HTTPStatus
from typing import TYPE_CHECKING, ClassVar

import flext_infra
from starlette.testclient import TestClient

from flext_web import web
from tests import c, h, m, p, r, s, tm, u

if TYPE_CHECKING:
    from collections.abc import Callable


class TestsFlextWebOperations:
    """HTTP contract of the published operations."""

    MARKER: ClassVar[str] = "unshowable-marker"
    TRANSFER: ClassVar[dict[str, str]] = {
        "day": "2026-12-25",
        "level": "high",
        "amount": "10.50",
        "folder": "receipts/december",
    }

    class Bank(s[str]):
        """Service with reads, writes and operations HTTP cannot honour."""

        name: str = "bank"

        @h.query()
        def status(self) -> p.Result[str]:
            """Report the state.

            Returns:
                The resulting ``p.Result[str]``.

            """
            return r[str].ok(self.name)

        @h.query(command=m.Tests.Transfer)
        def preview(self, request: p.Tests.Transfer) -> p.Result[str]:
            """Preview one transfer.

            Returns:
                The resulting ``p.Result[str]``.

            """
            return r[str].ok(TestsFlextWebOperations.rendered(self.name, request))

        @h.handler(command=m.Tests.Transfer)
        def transfer(self, request: p.Tests.Transfer) -> p.Result[str]:
            """Move money once.

            Returns:
                The resulting ``p.Result[str]``.

            """
            return r[str].ok(TestsFlextWebOperations.rendered(self.name, request))

        @h.query()
        def missing(self) -> p.Result[str]:
            """Fail with a mapped code.

            Returns:
                The resulting ``p.Result[str]``.

            """
            return r[str].fail(
                f"{self.name}: no such account", error_code=c.ErrorCode.NOT_FOUND
            )

        @h.query()
        def broken(self) -> p.Result[str]:
            """Fail with a cause nobody outside may read.

            Returns:
                The resulting ``p.Result[str]``.

            """
            return r[str].fail(f"{self.name}: {TestsFlextWebOperations.MARKER}")

        @h.query()
        def offline(self) -> p.Result[str]:
            """Fail because another service is down.

            Returns:
                The resulting ``p.Result[str]``.

            """
            return r[str].fail(
                f"{self.name}: {TestsFlextWebOperations.MARKER}",
                error_code=c.ErrorCode.EXTERNAL_SERVICE_ERROR,
            )

        @h.query()
        def defective(self) -> p.Result[str]:
            """Raise instead of answering.

            Raises:
                RuntimeError: Always.

            """
            message = f"{self.name}: {TestsFlextWebOperations.MARKER}"
            raise RuntimeError(message)

        @h.handler(command=m.Tests.Nightly.Transfer)
        def nightly(self, request: p.Tests.NightlyTransfer) -> p.Result[str]:
            """Move money overnight, with a request named like another one.

            Returns:
                The resulting ``p.Result[str]``.

            """
            return r[str].ok(f"{self.name} {request.batch}")

        @h.handler(options=m.DecoratorConfig(execution_mode="job"))
        def settle(self) -> p.Result[str]:
            """Settle the day as a job.

            Returns:
                The resulting ``p.Result[str]``.

            """
            return r[str].ok(self.name)

        @h.handler(options=m.DecoratorConfig(requires_ticket=True))
        def close(self) -> p.Result[str]:
            """Close the bank under a change ticket.

            Returns:
                The resulting ``p.Result[str]``.

            """
            return r[str].ok(self.name)

    class Badge:
        """Authorizer whose token is the scope it grants."""

        @staticmethod
        def authorize(
            authorization: str, *, required_scope: str | None = None
        ) -> p.Result[frozenset[str]]:
            """Admit a badge to the scope it names.

            Returns:
                The scope of the badge, or the refusal.

            """
            scheme, _, badge = authorization.partition(" ")
            if scheme != "Bearer" or not badge:
                return r[frozenset[str]].fail(
                    "no badge", error_code=c.ErrorCode.AUTHENTICATION_ERROR
                )
            if badge != required_scope:
                return r[frozenset[str]].fail(
                    "badge without the scope",
                    error_code=c.ErrorCode.AUTHORIZATION_ERROR,
                )
            return r[frozenset[str]].ok(frozenset({badge}))

    @staticmethod
    def rendered(name: str, request: p.Tests.Transfer) -> str:
        """Render every field with its native type.

        Returns:
            The text both transfer operations answer.

        """
        return (
            f"{name} {request.day:%d/%m/%Y} {request.level} {request.amount + 1} "
            f"{request.folder.name} {len(request.tags)}"
        )

    @classmethod
    def client(
        cls, *names: str, provide: Callable[[], p.Service[str]] | None = None
    ) -> TestClient:
        """Return a client of the application that publishes ``names``."""
        application = web.application(
            cls.Bank, names=names, provide=provide or cls.Bank, authorizer=cls.Badge()
        )
        return TestClient(tm.ok(application), raise_server_exceptions=False)

    @staticmethod
    def badge(scope: str) -> dict[str, str]:
        """Return the header of a caller that holds one scope."""
        return {"Authorization": f"Bearer {scope}"}

    @staticmethod
    def unavailable() -> p.Service[str]:
        """Refuse to build the service.

        Raises:
            AssertionError: Always.

        """
        message = "the service must not be built"
        raise AssertionError(message)

    def test_only_the_named_operations_are_published(self) -> None:
        """An unlisted operation has no route and no entry in the document."""
        client = self.client("status")

        document = client.get("/openapi.json")
        absent = client.post("/operations/transfer", headers=self.badge("write"))

        tm.that(document.status_code, eq=200)
        paths = document.json()["paths"]
        tm.that(
            [path for path in paths if path.startswith("/operations")],
            eq=["/operations/status"],
        )
        tm.that(absent.status_code, eq=404)

    def test_unknown_name_fails_at_composition(self) -> None:
        """A stale name raises before the application exists."""
        with flext_infra.FlextInfraTestRunner.nodes.raises(TypeError, match="absent"):
            self.client("absent")

    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize(
        "name", ["settle", "close"]
    )
    def test_a_policy_http_cannot_honour_is_refused(self, name: str) -> None:
        """Jobs and ticketed operations never become an endpoint."""
        refused = web.application(
            self.Bank, names=(name,), provide=self.Bank, authorizer=self.Badge()
        )

        tm.fail(refused, has=name, code=c.ErrorCode.CONFIGURATION_ERROR)

    def test_a_query_is_a_get_and_a_command_is_a_post(self) -> None:
        """Strict fields arrive as text in the query string and in the body."""
        client = self.client("preview", "transfer")

        read = client.get(
            "/operations/preview",
            params={**self.TRANSFER, "tags": ["a", "b"]},
            headers=self.badge("read"),
        )
        written = client.post(
            "/operations/transfer", json=self.TRANSFER, headers=self.badge("write")
        )

        tm.that(read.json(), eq="bank 25/12/2026 high 11.50 december 2")
        tm.that(written.json(), eq="bank 25/12/2026 high 11.50 december 0")

    def test_one_value_of_a_repeatable_field_is_a_list(self) -> None:
        """A single text of a list field is one item, not a string."""
        answered = self.client("preview").get(
            "/operations/preview",
            params={**self.TRANSFER, "tags": "only"},
            headers=self.badge("read"),
        )

        tm.that(answered.json(), eq="bank 25/12/2026 high 11.50 december 1")

    def test_the_document_describes_the_request_model(self) -> None:
        """The query lists its parameters and the command its body."""
        paths = self.client("preview", "transfer").get("/openapi.json").json()["paths"]

        parameters = paths["/operations/preview"]["get"]["parameters"]
        body = paths["/operations/transfer"]["post"]["requestBody"]
        tm.that(
            sorted(parameter["name"] for parameter in parameters),
            eq=sorted(m.Tests.Transfer.model_fields),
        )
        tm.that(body["content"]["application/json"]["schema"]["$ref"], has="Transfer")

    def test_requests_with_one_name_keep_their_own_component(self) -> None:
        """Two classes named alike are told apart by where they are declared."""
        document = self.client("transfer", "nightly").get("/openapi.json").json()

        body = document["paths"]["/operations/nightly"]["post"]["requestBody"]
        tm.that(body["content"]["application/json"]["schema"]["$ref"], has="Nightly")

    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize(
        ("headers", "status"),
        [({}, 401), ({"Authorization": "Bearer read"}, 403)],
        ids=["no-badge", "scope-of-a-read"],
    )
    def test_the_caller_is_admitted_before_the_input_is_read(
        self, headers: dict[str, str], status: int
    ) -> None:
        """An invalid body never hides the refusal nor builds the service."""
        refused = self.client("transfer", provide=self.unavailable).post(
            "/operations/transfer", content=b"{not json", headers=headers
        )

        tm.that(refused.status_code, eq=status)
        tm.that(
            "www-authenticate" in refused.headers, eq=status == HTTPStatus.UNAUTHORIZED
        )

    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize(
        ("body", "named"),
        [
            (b"{not json", c.Web.OPERATION_BODY_NOT_JSON),
            (b'["unshowable-marker"]', c.Web.OPERATION_BODY_NOT_JSON),
            (b"", "day"),
            (b'{"day": "unshowable-marker"}', "day"),
        ],
    )
    def test_invalid_input_names_the_field_and_never_the_value(
        self, body: bytes, named: str
    ) -> None:
        """The answer is a 422 without the text the caller sent."""
        rejected = self.client("transfer", provide=self.unavailable).post(
            "/operations/transfer", content=body, headers=self.badge("write")
        )

        tm.that(rejected.status_code, eq=422)
        tm.that(rejected.json()["code"], eq=c.ErrorCode.VALIDATION_ERROR)
        tm.that(rejected.json()["message"], has=named)
        tm.that(rejected.text, lacks=self.MARKER)

    def test_the_command_line_reports_the_same_input_failure(self) -> None:
        """HTTP adds nothing to the failure of the single entry."""
        (transfer,) = u.service_operations(self.Bank, names=("transfer",))
        direct = u.invoke_operation(transfer, self.Bank, {"day": "x"})

        rejected = self.client("transfer").post(
            "/operations/transfer", json={"day": "x"}, headers=self.badge("write")
        )

        tm.that(rejected.json()["message"], eq=direct.error)

    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize(
        ("name", "status", "code"),
        [
            ("missing", 404, c.ErrorCode.NOT_FOUND),
            ("offline", 503, c.ErrorCode.EXTERNAL_SERVICE_ERROR),
            ("broken", 500, c.ErrorCode.UNKNOWN_ERROR),
            ("defective", 500, c.ErrorCode.UNKNOWN_ERROR),
        ],
    )
    def test_each_failure_has_one_answer(
        self, name: str, status: int, code: str
    ) -> None:
        """A mapped failure keeps its code; a cause never leaves the server."""
        failed = self.client(name).get(
            f"/operations/{name}", headers=self.badge("read")
        )

        tm.that(failed.status_code, eq=status)
        tm.that(failed.json()["code"], eq=code)
        tm.that(failed.text, lacks=self.MARKER)

    def test_the_cause_of_an_internal_failure_is_logged(
        self, capfd: flext_infra.FlextInfraTestRunner.nodes.CaptureFixture[str]
    ) -> None:
        """The operator reads in the log what the caller does not."""
        self.client("broken").get("/operations/broken", headers=self.badge("read"))

        captured = capfd.readouterr()
        tm.that(captured.out + captured.err, has=self.MARKER)


__all__: list[str] = ["TestsFlextWebOperations"]
