from decimal import Decimal

from sqlalchemy import (
    Boolean,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from phoneshop.database import Base


class Product(Base):
    __tablename__ = "products"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)

    price: Mapped[Decimal] = mapped_column(
        Numeric(10, 2),
        nullable=False
    )

    image: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True
    )

    stock: Mapped[int] = mapped_column(Integer, nullable=False)

    is_sale: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False
    )

    sale_price: Mapped[Decimal | None] = mapped_column(
        Numeric(10, 2),
        nullable=True
    )

    category_id: Mapped[int | None] = mapped_column(
        ForeignKey("categories.id", ondelete="SET NULL"),
        nullable=True
    )

    category: Mapped["Category | None"] = relationship(
        back_populates="products"
    )

    @property
    def current_price(self):
        if self.is_sale and self.sale_price is not None:
            return self.sale_price
        return self.price

    def __repr__(self):
        return f"<Product(name={self.name!r})>"
