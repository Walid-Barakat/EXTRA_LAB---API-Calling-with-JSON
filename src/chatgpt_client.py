"""
Product listing generation logic.

By default, this lab uses a deterministic mock generator so the workflow can be tested
without spending API credits. Use --use-api to call the real ChatGPT API after setting
OPENAI_API_KEY in your .env or terminal environment.
"""

from __future__ import annotations

import json
import os
from decimal import Decimal

from .models import ListingOutput, ProductRequest


def _format_price(amount: Decimal, currency: str) -> str:
    """Format a Decimal price in a readable way."""
    symbol_by_currency = {
        "USD": "$",
        "CAD": "CA$",
        "EUR": "€",
        "GBP": "£",
    }
    symbol = symbol_by_currency.get(currency, "")
    return f"{symbol}{amount:,.2f} {currency}"


def generate_mock_listing(product: ProductRequest) -> ListingOutput:
    """
    Local no-cost generator used for testing and screenshots.

    This keeps the lab reliable because validation and batch processing can be tested
    even when the API key is missing or the network is unavailable.
    """
    audience = product.target_audience or "online shoppers"
    feature_text = product.features or ["carefully selected materials", "everyday usefulness", "easy setup"]

    title = f"{product.name} for {audience}".strip()
    if len(title) > 90:
        title = title[:87].rstrip() + "..."

    bullets = [
        f"Designed for {audience} with a {product.tone} style.",
        f"Includes {feature_text[0].lower()}.",
        f"Ships as a {product.condition} item with quantity available: {product.quantity}.",
    ]

    if len(feature_text) > 1:
        bullets.append(f"Also features {feature_text[1].lower()}.")

    description_source = product.description or (
        f"{product.name} is a {product.category} product built for {audience}. "
        f"It focuses on {', '.join(feature_text[:3]).lower()}."
    )

    description = (
        f"{description_source} This listing was generated only after the incoming JSON "
        f"passed Pydantic validation, so the product data is complete and safe to process."
    )

    keywords = [
        product.name.lower(),
        product.category,
        product.condition,
        *[tag.lower() for tag in product.tags[:4]],
    ]

    # Ensure at least 3 SEO keywords.
    while len(keywords) < 3:
        keywords.append(f"{product.category} product")

    output = {
        "title": title,
        "bullet_points": bullets[:6],
        "description": description,
        "seo_keywords": keywords[:10],
        "price_display": _format_price(product.discount_price or product.price, product.currency),
        "category": product.category,
    }

    return ListingOutput.model_validate(output)


def generate_listing_with_chatgpt(product: ProductRequest, model: str | None = None) -> ListingOutput:
    """
    Call the ChatGPT API and validate the structured output.

    This function imports OpenAI inside the function so the rest of the lab can run
    without the openai package until you are ready to use the API.
    """
    from dotenv import load_dotenv
    from openai import OpenAI

    load_dotenv()

    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError(
            "OPENAI_API_KEY is missing. Add it to .env or export it in your terminal."
        )

    selected_model = model or os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    client = OpenAI(api_key=api_key)

    product_json = json.dumps(product.model_dump(mode="json"), indent=2)

    system_message = (
        "You are an e-commerce copywriter. Return only valid JSON with these keys: "
        "title, bullet_points, description, seo_keywords, price_display, category. "
        "Do not include markdown."
    )

    user_message = f"""
Create a high-quality product listing from this validated product payload.

Rules:
- title: 10 to 90 characters
- bullet_points: 3 to 6 useful bullets
- description: 40 to 1500 characters
- seo_keywords: 3 to 10 keywords
- price_display: formatted price with currency
- category: same category as the input

Validated payload:
{product_json}
""".strip()

    response = client.chat.completions.create(
        model=selected_model,
        temperature=0.2,
        response_format={"type": "json_object"},
        messages=[
            {"role": "system", "content": system_message},
            {"role": "user", "content": user_message},
        ],
    )

    content = response.choices[0].message.content
    if not content:
        raise RuntimeError("ChatGPT returned an empty response")

    return ListingOutput.model_validate_json(content)


def generate_listing(
    product: ProductRequest,
    *,
    use_api: bool = False,
    model: str | None = None,
) -> ListingOutput:
    """Generate and validate a listing using either the API or the local mock generator."""
    if use_api:
        return generate_listing_with_chatgpt(product, model=model)

    return generate_mock_listing(product)
