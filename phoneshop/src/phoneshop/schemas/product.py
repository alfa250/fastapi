from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class ProductBase(BaseModel):
    name: str
    description: str
    price: Decimal = Field(gt=0)
    image: str | None = None
    stock: int = Field(ge=0)
    is_sale: bool = False
    sale_price: Decimal | None = Field(default=None, gt=0)
    category_id: int | None = None


class ProductCreate(ProductBase):
    pass


class ProductUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
    price: Decimal | None = Field(default=None, gt=0)
    image: str | None = None
    stock: int | None = Field(default=None, ge=0)
    is_sale: bool | None = None
    sale_price: Decimal | None = Field(default=None, gt=0)
    category_id: int | None = None


class ProductResponse(ProductBase):
    id: int
    current_price: Decimal

    model_config = ConfigDict(from_attributes=True)

class PaginatedProductResponse(BaseModel):
    total_products: int
    current_page: int
    page_size: int
    total_pages: int
    products: list[ProductResponse]