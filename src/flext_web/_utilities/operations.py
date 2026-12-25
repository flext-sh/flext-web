"""HTTP routes derived from the published operations of a service (ADR-041).

FastAPI derives the schema from the request model. The core runs the operation, so
HTTP reports the same input failure as every other transport.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import inspect
import types
from http import HTTPMethod, HTTPStatus
from typing import TYPE_CHECKING, Annotated, override

from fastapi import Body, Query
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import JSONResponse
from fastapi.routing import APIRoute
from flext_cli import e, r, u

from flext_web import c, m, t

if TYPE_CHECKING:
    from collections.abc import Callable, Coroutine

    from fastapi import FastAPI, Request

    from flext_web import p


class FlextWebUtilitiesOperations:
    """Publish service operations on a FastAPI application."""

    class Documentation:
        """Endpoint that only carries a signature; the route serves the request."""

        def __init__(self, signature: inspect.Signature) -> None:
            """Keep the signature FastAPI reads."""
            self.__signature__ = signature

        def __call__(self) -> None:
            """Do nothing: ``OperationRoute`` never calls its endpoint."""

    class OperationRoute(APIRoute):
        """One operation: FastAPI documents it, the core validates and runs it."""

        def __init__(
            self,
            operation: p.ServiceOperation,
            provide: Callable[[], p.Service[p.Base]],
            authorizer: p.Web.OperationAuthorizer,
        ) -> None:
            """Bind one operation to its provider and its authorizer."""
            self._operation = operation
            self._provide = provide
            self._authorizer = authorizer
            self._reads = operation.kind == c.HandlerType.QUERY
            self._repeatable = self._repeatable_names(operation.request)
            super().__init__(
                f"{c.Web.OPERATIONS_PATH}/{operation.public_name}",
                self._documentation(),
                methods=[HTTPMethod.GET if self._reads else HTTPMethod.POST],
                name=operation.name,
                summary=operation.summary,
                description=inspect.getdoc(operation.handler) or operation.summary,
                responses={"default": {"model": m.Web.OperationFailure}},
            )

        @staticmethod
        def _repeatable_names(
            request: t.ModelClass[t.BaseModelType] | None,
        ) -> frozenset[str]:
            """Return the request fields that take a list in the query string."""
            if request is None:
                return frozenset()
            schema = request.model_json_schema()
            definitions = schema.get("$defs", {})

            def resolved(node: t.JsonDict) -> t.JsonDict:
                """Return the node a reference names, or the node itself."""
                reference = node.get("$ref")
                return (
                    resolved(definitions[reference.rpartition("/")[2]])
                    if isinstance(reference, str)
                    else node
                )

            def takes_a_list(node: t.JsonDict) -> bool:
                """Return whether one alternative of the node is an array."""
                declared = resolved(node)
                return declared.get("type") == "array" or any(
                    takes_a_list(option) for option in declared.get("anyOf", ())
                )

            return frozenset(
                name
                for name, declared in resolved(schema).get("properties", {}).items()
                if takes_a_list(declared)
            )

        def _documentation(self) -> FlextWebUtilitiesOperations.Documentation:
            """Return the endpoint FastAPI reads to derive the OpenAPI schema."""
            request = self._operation.request
            parameters = []
            if request is not None:
                # FastAPI documents the field of a deferred model only by building
                # it late, when Pydantic warns about the alias FastAPI gave it.
                documented = types.new_class(
                    request.__name__,
                    (request,),
                    {"defer_build": False},
                    lambda namespace: namespace.update(
                        __doc__=request.__doc__,
                        __module__=request.__module__,
                        __qualname__=request.__qualname__,
                    ),
                )
                parameters.append(
                    inspect.Parameter(
                        "request",
                        inspect.Parameter.KEYWORD_ONLY,
                        annotation=Annotated[
                            documented, Query() if self._reads else Body()
                        ],
                    )
                )
            return FlextWebUtilitiesOperations.Documentation(
                inspect.Signature(parameters)
            )

        @override
        def get_route_handler(
            self,
        ) -> Callable[[Request], Coroutine[None, None, JSONResponse]]:
            """Return the handler that admits the caller before it reads input."""
            return self._serve

        async def _serve(self, request: Request) -> JSONResponse:
            """Admit the caller, then parse the input and run the operation.

            Returns:
                The value of the operation, or the answer to its failure.

            """
            admitted = await run_in_threadpool(
                self._authorizer.authorize,
                request.headers.get("authorization", ""),
                required_scope=self._operation.scope,
            )
            if admitted.failure:
                return self._refusal(admitted)
            payload = (
                r[t.JsonMapping].ok(self._query(request))
                if self._reads
                else self._body(await request.body())
            )
            if payload.failure:
                return self._refusal(payload)
            result = await run_in_threadpool(
                u.invoke_operation, self._operation, self._provide, payload.value
            )
            if result.failure:
                return self._refusal(result)
            return JSONResponse(u.normalize_to_json_value(result.value))

        @staticmethod
        def _body(raw: bytes) -> p.Result[t.JsonMapping]:
            """Parse a JSON object; an empty body is an empty object.

            Returns:
                The parsed object, or a ``VALIDATION_ERROR`` failure.

            """
            try:
                return r[t.JsonMapping].ok(
                    u.json_dict_adapter().validate_json(raw or b"{}")
                )
            except c.ValidationError as exc:
                return r[t.JsonMapping].fail(
                    f"{c.Web.OPERATION_BODY_NOT_JSON}: {e.error_text(exc)}",
                    error_code=c.ErrorCode.VALIDATION_ERROR,
                    exception=exc,
                )

        def _query(self, request: Request) -> t.JsonMapping:
            """Read the query string; only a repeatable field carries a list.

            Returns:
                One text per name, or every text of a repeatable name.

            """
            return {
                name: values if name in self._repeatable else values[-1]
                for name in request.query_params
                if (values := request.query_params.getlist(name))
            }

        def _refusal(self, failure: p.FailureLike) -> JSONResponse:
            """Answer a failure with the status its code maps to.

            The cause of a server-side failure is logged and never sent
            (ADR-041 Decision 6).

            Returns:
                The status, the code and a text that is safe to show.

            """
            status = c.Web.OPERATION_FAILURE_STATUS.get(
                failure.error_code or "", HTTPStatus.INTERNAL_SERVER_ERROR
            )
            code, message = failure.error_code, failure.error
            if status.is_server_error:
                u.fetch_logger(__name__).error(
                    "operation failed",
                    operation=self._operation.name,
                    error=failure.error,
                    error_code=failure.error_code,
                    exc_info=failure.exception,
                )
                message = status.phrase
            if status is HTTPStatus.INTERNAL_SERVER_ERROR:
                code = c.ErrorCode.UNKNOWN_ERROR
            answer = m.Web.OperationFailure(code=code or "", message=message or "")
            return JSONResponse(
                answer.model_dump(mode="json"),
                status_code=status,
                headers=(
                    {"WWW-Authenticate": "Bearer"}
                    if status is HTTPStatus.UNAUTHORIZED
                    else None
                ),
            )

    @classmethod
    def publish_operations(
        cls,
        app: FastAPI,
        operations: tuple[p.ServiceOperation, ...],
        *,
        provide: Callable[[], p.Service[p.Base]],
        authorizer: p.Web.OperationAuthorizer,
    ) -> FastAPI:
        """Add one route per operation to the application.

        Returns:
            The same application.

        """
        app.router.routes.extend(
            cls.OperationRoute(operation, provide, authorizer)
            for operation in operations
        )
        app.add_exception_handler(Exception, cls._crash)
        return app

    @staticmethod
    def _crash(_request: Request, _defect: Exception) -> JSONResponse:
        """Answer a defect with the documented body of a failure.

        Starlette raises the exception again after this answer, so the server
        logs its traceback.

        Returns:
            The answer of an unknown failure, without its cause.

        """
        status = HTTPStatus.INTERNAL_SERVER_ERROR
        answer = m.Web.OperationFailure(
            code=c.ErrorCode.UNKNOWN_ERROR, message=status.phrase
        )
        return JSONResponse(answer.model_dump(mode="json"), status_code=status)


__all__: list[str] = ["FlextWebUtilitiesOperations"]
