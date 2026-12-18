from enum import Enum
from typing import Dict, List, Optional, Union

from pydantic import BaseModel, Field

from scrapegraphai.utils.schema_trasform import transform_schema


class Seller(BaseModel):
    name: str


class Color(str, Enum):
    RED = "red"
    BLUE = "blue"


class Product(BaseModel):
    title: str = Field(description="Product title")
    price: Optional[float] = Field(default=None, description="Price in USD")
    tags: Optional[List[str]] = None
    seller: Optional[Seller] = None


def test_transform_schema_keeps_optional_fields():
    result = transform_schema(Product.model_json_schema())

    assert result == {
        "title": {"type": "string", "description": "Product title"},
        "price": {"type": "number", "description": "Price in USD"},
        "tags": ["string"],
        "seller": {"name": {"type": "string", "description": ""}},
    }


class Listing(BaseModel):
    color: Color = Field(description="Listing color")
    mixed: Union[int, str]
    matrix: List[List[int]]
    sellers_by_name: Dict[str, Seller]
    maybe_sellers: List[Optional[Seller]]


def test_transform_schema_keeps_enum_union_and_nested_fields():
    result = transform_schema(Listing.model_json_schema())

    assert result["color"] == {
        "type": "string",
        "description": "Listing color",
        "enum": ["red", "blue"],
    }
    assert result["mixed"] == {
        "anyOf": [
            {"type": "integer", "description": ""},
            {"type": "string", "description": ""},
        ]
    }
    assert result["matrix"] == [["integer"]]
    assert result["sellers_by_name"] == {
        "type": "object",
        "description": "",
        "additionalProperties": {"name": {"type": "string", "description": ""}},
    }
    assert result["maybe_sellers"] == [{"name": {"type": "string", "description": ""}}]
