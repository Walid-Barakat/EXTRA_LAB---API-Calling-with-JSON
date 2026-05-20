"""
API with JSON Validation using Pydantic - Complete Lab Solution

Run examples:
    python api_json_validation.py --file data/product_valid.json
    python api_json_validation.py --file data/product_invalid.json
    python api_json_validation.py --batch data/product_batch.json
    python api_json_validation.py --file data/product_valid.json --use-api

This script is intentionally the main entry point for the lab. The reusable logic is
refactored into helper files under src/ to keep the workflow clean and maintainable.
"""

from __future__ import annotations

import argparse
import json
from typing import Any

# Re-export these classes/functions so this file still clearly contains the lab solution.
from src.handlers import handle_client_request, process_batch_payloads
from src.models import ListingOutput, ProductRequest
from src.validation import load_json_file


def run_pydantic_basics_demo() -> None:
    """Small demo matching Step 1 of the lab: valid data passes, invalid data fails."""
    print("=" * 50)
    print("PYDANTIC BASICS")
    print("=" * 50)

    valid_payload = {
        "name": "Widget",
        "price": 10.99,
        "category": "home",
        "features": ["Small", "Useful"],
    }

    invalid_payload = {
        "name": "Widget",
        "price": -10.99,
        "category": "home",
        "features": ["Small"],
    }

    print("\n1. Valid data:")
    print(ProductRequest.model_validate(valid_payload))

    print("\n2. Invalid data:")
    print(handle_client_request(invalid_payload))


def _print_json(data: Any) -> None:
    """Pretty-print JSON-safe output."""
    print(json.dumps(data, indent=2, ensure_ascii=False))


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate product JSON and generate listings.")
    parser.add_argument("--file", help="Path to one JSON object request file.")
    parser.add_argument("--batch", help="Path to one JSON file containing a list of request objects.")
    parser.add_argument("--use-api", action="store_true", help="Call ChatGPT API instead of local mock generator.")
    parser.add_argument("--model", default=None, help="Optional OpenAI model name.")
    parser.add_argument("--demo", action="store_true", help="Run the basic Pydantic demo.")

    args = parser.parse_args()

    if args.demo:
        run_pydantic_basics_demo()
        return

    if not args.file and not args.batch:
        parser.error("Choose --file, --batch, or --demo.")

    if args.file and args.batch:
        parser.error("Choose only one: --file or --batch.")

    if args.file:
        payload = load_json_file(args.file)
        if not isinstance(payload, dict):
            raise ValueError("--file must point to a JSON object, not a list or other value.")
        result = handle_client_request(payload, use_api=args.use_api, model=args.model)
        _print_json(result)
        return

    if args.batch:
        payloads = load_json_file(args.batch)
        if not isinstance(payloads, list):
            raise ValueError("--batch must point to a JSON array/list.")
        result = process_batch_payloads(payloads, use_api=args.use_api, model=args.model)
        _print_json(result)
        return


if __name__ == "__main__":
    main()
