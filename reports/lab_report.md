# API Calling with JSON Validation Lab Report

## What I built

I built a validated product listing workflow. The program accepts product data as JSON, validates it with Pydantic, processes only valid records, generates a product listing, validates the generated output, and returns a consistent response for both success and error cases.

## How Pydantic validation works

Pydantic models define the expected structure of the JSON request. Each field has a type, such as `str`, `Decimal`, `int`, or `list[str]`, and many fields also have rules such as minimum length, maximum length, allowed values, and numeric ranges. When a JSON payload is passed into `ProductRequest.model_validate(...)`, Pydantic converts safe values, rejects invalid values, and returns clear validation errors.

## Validation rules used

The input model requires a product name, positive price, allowed category, valid quantity, and enough listing context through either a description or features. The model rejects unknown fields so bad client data is not silently ignored. A custom rule also checks that `discount_price` is lower than `price`. The output model requires a title, bullet points, description, SEO keywords, price display, and category.

## Benefits of validation

Validation prevents incomplete, unsafe, or low-quality data from reaching the ChatGPT API. This saves time and API cost because invalid requests are rejected before processing. It also improves debugging because clients receive structured error messages that identify exactly which fields failed.

## Challenges and improvements

The main challenge was deciding how strict validation should be. If the model is too strict, good records may be rejected. If it is too loose, bad records can reach the API. I improved the workflow by adding field-level validation, cross-field business rules, output validation, a reusable `handle_client_request` function, and batch processing that keeps running even when some records are invalid.

## Evidence of successful testing

The project includes valid, invalid, malformed, and batch JSON examples in the `data/` folder. Running `python api_json_validation.py --file data/product_valid.json` produces a success response. Running `python api_json_validation.py --file data/product_invalid.json` produces structured validation errors. Running `python api_json_validation.py --batch data/product_batch.json` returns a summary showing both successes and failures.
