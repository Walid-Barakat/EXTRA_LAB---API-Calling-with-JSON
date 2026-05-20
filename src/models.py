"""
Pydantic models for product request validation and ChatGPT listing output validation.

This file uses Pydantic v2 syntax:
- Field(...) for field-level rules
- field_validator for field-specific custom rules
- model_validator for cross-field business rules
"""

from __future__ import annotations

from decimal import Decimal
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


Category = Literal[
    "electronics",
    "home",
    "fashion",
    "beauty",
    "sports",
    "toys",
    "books",
    "other",
]

Currency = Literal["USD", "CAD", "EUR", "GBP"]
Condition = Literal["new", "used", "refurbished"]
Tone = Literal["professional", "friendly", "luxury", "playful"]


class ProductRequest(BaseModel):
    """
    Validates the JSON payload received from a client before any API call.

    Business rules:
    - Product name must not be empty.
    - Price must be positive and realistic.
    - Quantity must be at least 1.
    - Category, currency, condition, and tone must come from approved values.
    - Either description or features must be provided so the listing generator has enough context.
    - Discount price, when present, must be lower than the regular price.
    - Extra unknown fields are rejected to prevent silent data quality problems.
    """

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
        validate_assignment=True,
    )

    name: str = Field(..., min_length=2, max_length=120)
    price: Decimal = Field(..., gt=0, le=Decimal("100000"))
    currency: Currency = "USD"
    category: Category
    condition: Condition = "new"
    quantity: int = Field(default=1, ge=1, le=10000)
    description: str | None = Field(default=None, max_length=1000)
    features: list[str] = Field(default_factory=list, max_length=10)
    target_audience: str | None = Field(default=None, max_length=100)
    tone: Tone = "friendly"
    tags: list[str] = Field(default_factory=list, max_length=10)
    additional_info: dict[str, Any] = Field(default_factory=dict)
    discount_price: Decimal | None = Field(default=None, gt=0)

    @field_validator("features", "tags")
    @classmethod
    def clean_string_lists(cls, values: list[str]) -> list[str]:
        """Remove blank entries and duplicates while preserving order."""
        cleaned: list[str] = []
        seen: set[str] = set()

        for item in values:
            stripped = item.strip()
            if not stripped:
                raise ValueError("List items cannot be blank strings")

            key = stripped.lower()
            if key not in seen:
                cleaned.append(stripped)
                seen.add(key)

        return cleaned

    @model_validator(mode="after")
    def validate_business_rules(self) -> "ProductRequest":
        """Apply cross-field rules that depend on more than one field."""
        if not self.description and not self.features:
            raise ValueError("Provide either a product description or at least one feature")

        if self.discount_price is not None and self.discount_price >= self.price:
            raise ValueError("discount_price must be lower than price")

        return self


class ListingOutput(BaseModel):
    """
    Validates the generated product listing output.

    The lab asks us to validate input before processing and output after processing.
    This model makes sure the ChatGPT response has a predictable shape.
    """

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
        validate_assignment=True,
    )

    title: str = Field(..., min_length=10, max_length=90)
    bullet_points: list[str] = Field(..., min_length=3, max_length=6)
    description: str = Field(..., min_length=40, max_length=1500)
    seo_keywords: list[str] = Field(..., min_length=3, max_length=10)
    price_display: str = Field(..., min_length=3, max_length=40)
    category: str = Field(..., min_length=2, max_length=40)

    @field_validator("bullet_points", "seo_keywords")
    @classmethod
    def output_lists_cannot_be_blank(cls, values: list[str]) -> list[str]:
        """Generated list fields must contain useful non-empty strings."""
        cleaned: list[str] = []

        for item in values:
            stripped = item.strip()
            if not stripped:
                raise ValueError("Generated list items cannot be blank strings")
            cleaned.append(stripped)

        return cleaned
