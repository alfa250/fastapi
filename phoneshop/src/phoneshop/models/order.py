from datetime import datetime
from decimal import Decimal
from sqlalchemy import (
    DateTime,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Enum,
    Text
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from phoneshop.database import Base


class Order(Base):
    __tablename__ = "orders"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    order_number: Mapped[str] = mapped_column(
        String(20),
        unique=True,
        nullable=False
    )

    customer_name: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )
    customer_phone: Mapped[str] = mapped_column(
    String(20),
    nullable=False
    )

    customer_address: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )
    date_created: Mapped[datetime] = mapped_column(
    DateTime,
    default=datetime.utcnow,
    nullable=False
    )
    status: Mapped[str] = mapped_column(
    Enum("Pending", "Confirmed", "Canceled", name="order_status"),
    default="Pending",
    nullable=False
    )
    total_amount: Mapped[Decimal] = mapped_column(
    Numeric(10, 2),
    default=Decimal("0.00"),
    nullable=False
    )
    items: Mapped[list["OrderItem"]] = relationship(
    back_populates="order",
    cascade="all, delete-orphan"
    )



class OrderItem(Base):
    __tablename__ = "order_items"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    
    order_id: Mapped[int] = mapped_column(
    ForeignKey("orders.id", ondelete="CASCADE"),
    nullable=False
    )

    product_id: Mapped[int] = mapped_column(
        ForeignKey("products.id", ondelete="RESTRICT"),
        nullable=False
    )

    quantity: Mapped[int] = mapped_column(
    Integer,
    default=1,
    nullable=False
    )

    price: Mapped[Decimal] = mapped_column(
        Numeric(10, 2),
        nullable=False
    )

    order: Mapped["Order"] = relationship(
    back_populates="items"
    )

    product: Mapped["Product"] = relationship()

    @property
    def subtotal(self) -> Decimal:
        return self.price * self.quantity

