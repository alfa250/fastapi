from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select, or_, asc, desc, func
from sqlalchemy.orm import Session

from phoneshop.database import get_db
from phoneshop.models import Product, Category
from phoneshop.schemas.product import (
    ProductCreate,
    ProductUpdate,
    ProductResponse,
    PaginatedProductResponse)

router = APIRouter(
    prefix="/products",
    tags=["Products"]
)




@router.get("/", response_model=PaginatedProductResponse)
def get_products(
    category_id: int | None = None,
    is_sale: bool | None = None,
    search: str | None = None,
    ordering: str | None = None,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=100),
    db: Session = Depends(get_db)
    ):
    statement = select(Product)
    count_statement = select(func.count(Product.id))

    # Filter by category
    if category_id is not None:
        statement = statement.where(
            Product.category_id == category_id
        )
        count_statement = count_statement.where(
            Product.category_id == category_id
        )
    # Filter by sale status
    if is_sale is not None:
        statement = statement.where(
            Product.is_sale == is_sale
        )
    count_statement = count_statement.where(
        Product.category_id == category_id
    )

    # Search by product name or description
    if search:
        statement = statement.where(
            or_(
                Product.name.ilike(f"%{search}%"),
                Product.description.ilike(f"%{search}%")
            )
        )
        count_statement = count_statement.where(
            or_(
                Product.name.ilike(f"%{search}%"),
                Product.description.ilike(f"%{search}%")
            )
        )

    # Define available ordering options
    ordering_options = {
        "price": asc(Product.price),
        "-price": desc(Product.price),
        "name": asc(Product.name),
        "-name": desc(Product.name),
    }

    # Apply ordering
    if ordering is not None:
        if ordering not in ordering_options:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid ordering field. Use price, -price, name or -name."
            )

        statement = statement.order_by(ordering_options[ordering])

    # Get the total number of matching products.
    total_products = db.scalar(count_statement)

    # Calculate the offset.
    offset = (page - 1) * page_size

    # Retrieve products for the requested page.
    products = db.scalars(
        statement.offset(offset).limit(page_size)
    ).all()

    # Calculate the total number of pages.
    total_pages = (total_products + page_size - 1) // page_size

    return {
        "total_products": total_products,
        "current_page": page,
        "page_size": page_size,
        "total_pages": total_pages,
        "products": products
    }

@router.get("/{product_id}", response_model=ProductResponse)
def get_product(product_id: int, db: Session = Depends(get_db)):
    product = db.get(Product, product_id)

    if product is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )

    return product


@router.post(
    "/",
    response_model=ProductResponse,
    status_code=status.HTTP_201_CREATED
)
def create_product(
    product_data: ProductCreate,
    db: Session = Depends(get_db)
):
    if product_data.category_id is not None:
        category = db.get(Category, product_data.category_id)

        if category is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Category not found"
            )

    new_product = Product(**product_data.model_dump())

    db.add(new_product)
    db.commit()
    db.refresh(new_product)

    return new_product

@router.patch("/{product_id}", response_model=ProductResponse)
def update_product(
    product_id: int,
    product_data: ProductUpdate,
    db: Session = Depends(get_db)
):
    product = db.get(Product, product_id)

    if product is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )

    update_data = product_data.model_dump(exclude_unset=True)

    if "category_id" in update_data and update_data["category_id"] is not None:
        category = db.get(Category, update_data["category_id"])

        if category is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Category not found"
            )

    for field, value in update_data.items():
        setattr(product, field, value)

    db.commit()
    db.refresh(product)

    return product


@router.delete("/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_product(
    product_id: int,
    db: Session = Depends(get_db)
):
    product = db.get(Product, product_id)

    if product is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )

    db.delete(product)
    db.commit()

    return None