"""
Validation helper functions for JSON files and Pydantic error formatting.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from pydantic import ValidationError

from .models import ProductRequest


def load_json_file(path: str | Path) -> Any:
    """
    Load JSON from disk.

    JSON syntax errors are handled separately from Pydantic validation errors.
    That makes debugging easier for the client and for the developer.
    """
    file_path = Path(path)

    try:
        with file_path.open("r", encoding="utf-8") as file:
            return json.load(file)
    except FileNotFoundError as exc:
        raise ValueError(f"JSON file not found: {file_path}") from exc
    except json.JSONDecodeError as exc:
        raise ValueError(
            f"Invalid JSON syntax in {file_path}: line {exc.lineno}, column {exc.colno}. "
            f"Details: {exc.msg}"
        ) from exc


def validate_product_payload(payload: dict[str, Any]) -> ProductRequest:
    """Validate one client product payload and return a strongly typed model."""
    return ProductRequest.model_validate(payload)


def format_pydantic_errors(error: ValidationError) -> list[dict[str, Any]]:
    """
    Convert Pydantic's ValidationError into a clean JSON-safe error list.

    Example output:
    [
      {"field": "price", "message": "Input should be greater than 0", "type": "greater_than"}
    ]
    """
    formatted: list[dict[str, Any]] = []

    for item in error.errors():
        location = ".".join(str(part) for part in item.get("loc", [])) or "__root__"

        formatted.append(
            {
                "field": location,
                "message": item.get("msg", "Validation error"),
                "type": item.get("type", "validation_error"),
            }
        )

    return formatted
