"""
Reusable client request handlers.

The main lab requirement is handled here:
1. Validate client input.
2. Process only valid input.
3. Validate generated output.
4. Return a consistent response shape for success and error cases.
5. Process batch requests without stopping on the first error.
"""

from __future__ import annotations

from typing import Any

from pydantic import ValidationError

from .chatgpt_client import generate_listing
from .models import ProductRequest
from .validation import format_pydantic_errors


def handle_client_request(
    payload: dict[str, Any],
    *,
    use_api: bool = False,
    model: str | None = None,
) -> dict[str, Any]:
    """
    Validate one payload, generate a listing, validate the output, and return JSON-safe data.

    This is the reusable entry point that could later be used inside a Flask or FastAPI route.
    """
    try:
        product = ProductRequest.model_validate(payload)
    except ValidationError as exc:
        return {
            "ok": False,
            "status": "validation_error",
            "phase": "input_validation",
            "data": None,
            "errors": format_pydantic_errors(exc),
        }

    try:
        listing = generate_listing(product, use_api=use_api, model=model)
    except ValidationError as exc:
        return {
            "ok": False,
            "status": "validation_error",
            "phase": "output_validation",
            "data": None,
            "errors": format_pydantic_errors(exc),
        }
    except Exception as exc:
        return {
            "ok": False,
            "status": "processing_error",
            "phase": "listing_generation",
            "data": None,
            "errors": [
                {
                    "field": "__processing__",
                    "message": str(exc),
                    "type": exc.__class__.__name__,
                }
            ],
        }

    return {
        "ok": True,
        "status": "success",
        "phase": "complete",
        "data": listing.model_dump(mode="json"),
        "errors": [],
    }


def process_batch_payloads(
    payloads: list[Any],
    *,
    use_api: bool = False,
    model: str | None = None,
) -> dict[str, Any]:
    """
    Process mixed valid and invalid payloads.

    Invalid records are reported individually; they do not stop the full batch.
    """
    results: list[dict[str, Any]] = []

    for index, payload in enumerate(payloads):
        if not isinstance(payload, dict):
            response = {
                "ok": False,
                "status": "validation_error",
                "phase": "input_validation",
                "data": None,
                "errors": [
                    {
                        "field": "__root__",
                        "message": "Each batch item must be a JSON object/dictionary",
                        "type": "type_error",
                    }
                ],
            }
        else:
            response = handle_client_request(payload, use_api=use_api, model=model)

        response["request_index"] = index
        results.append(response)

    successes = sum(1 for item in results if item["ok"])
    failures = len(results) - successes

    return {
        "summary": {
            "total": len(results),
            "successes": successes,
            "failures": failures,
        },
        "results": results,
    }
