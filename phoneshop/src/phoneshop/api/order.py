from decimal import Decimal
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy import select, func
from sqlalchemy.orm import Session, selectinload
from uuid import uuid4
from phoneshop.database import get_db
from phoneshop.models import Order, OrderItem, Product
from phoneshop.schemas.order import (
    OrderCreate,
    OrderResponse,
    OrderStatusUpdate,
    PaginatedOrderResponse
    )

router = APIRouter(
    prefix="/orders",
    tags=["Orders"]
)


@router.post(
    "/",
    response_model=OrderResponse,
    status_code=status.HTTP_201_CREATED
)
def create_order(
    order_data: OrderCreate,
    db: Session = Depends(get_db)
    ):
    try:
        with db.begin():
            order_items = []
            total_amount = Decimal("0.00")
            products = {}

            # Retrieve and lock all selected products.
            for item in sorted(
                order_data.items,
                key=lambda item: item.product_id
            ):
                statement = (
                    select(Product)
                    .where(Product.id == item.product_id)
                    .with_for_update()
                )

                product = db.scalar(statement)

                if product is None:
                    raise HTTPException(
                        status_code=status.HTTP_404_NOT_FOUND,
                        detail=f"Product with ID {item.product_id} not found"
                    )

                if product.stock < item.quantity:
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail=f"Insufficient stock for {product.name}"
                    )

                products[item.product_id] = product

            # Calculate prices and update stock.
            for item in order_data.items:
                product = products[item.product_id]

                item_price = product.current_price
                subtotal = item_price * item.quantity

                total_amount += subtotal

                order_items.append(
                    OrderItem(
                        product=product,
                        quantity=item.quantity,
                        price=item_price
                    )
                )

                product.stock -= item.quantity

            # Create the order.
            order = Order(
                order_number=f"ORD-{uuid4().hex[:8].upper()}",
                customer_name=order_data.customer_name,
                customer_phone=order_data.customer_phone,
                customer_address=order_data.customer_address,
                total_amount=total_amount,
                items=order_items
            )

            db.add(order)

        db.refresh(order)
        return order

    except HTTPException:
        raise
@router.get(
    "/",
    response_model=PaginatedOrderResponse,
    status_code=status.HTTP_200_OK
    )
def get_orders(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=100),
    db: Session = Depends(get_db)
    ):
    # Count all orders.
    count_statement = select(func.count(Order.id))
    total_orders = db.scalar(count_statement)

    # Calculate pagination.
    offset = (page - 1) * page_size

    # Retrieve orders for the requested page.
    statement = (
        select(Order)
        .options(selectinload(Order.items))
        .order_by(Order.date_created.desc(), Order.id.desc())
        .offset(offset)
        .limit(page_size)
    )

    orders = db.scalars(statement).all()

    # Calculate total pages.
    total_pages = (total_orders + page_size - 1) // page_size

    return {
        "total_orders": total_orders,
        "current_page": page,
        "page_size": page_size,
        "total_pages": total_pages,
        "orders": orders
    }

@router.patch(
    "/{order_id}/status",
    response_model=OrderResponse,
    status_code=status.HTTP_200_OK
)
def update_order_status(
    order_id: int,
    order_data: OrderStatusUpdate,
    db: Session = Depends(get_db)
):
    statement = select(Order).where(Order.id == order_id)

    order = db.scalar(statement)

    if order is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Order with ID {order_id} not found"
        )

    order.status = order_data.status

    db.commit()
    db.refresh(order)

    return order

@router.delete(
    "/{order_id}",
    status_code=status.HTTP_200_OK
)
def delete_order(
    order_id: int,
    db: Session = Depends(get_db)
    ):
    statement = select(Order).where(Order.id == order_id)

    order = db.scalar(statement)

    if order is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Order with ID {order_id} not found"
        )

    db.delete(order)
    db.commit()

    return {
        "message": f"Order {order.order_number} deleted successfully"
    }