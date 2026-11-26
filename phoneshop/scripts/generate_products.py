
import random
from decimal import Decimal

from faker import Faker

from phoneshop.database import SessionLocal
from phoneshop.models import Category, Product


fake = Faker()

# Phone brands and some model names
phone_models = {
    "Infinix": ["Smart 10", "Hot 50", "Note 40", "Zero 40"],
    "Tecno": ["Spark 30", "Camon 30", "Pop 9", "Phantom V Fold"],
    "Samsung": ["Galaxy A15", "Galaxy A25", "Galaxy S24", "Galaxy S25"],
    "Apple": ["iPhone 13", "iPhone 14", "iPhone 15", "iPhone 16"],
    "Redmi": ["Redmi 13", "Redmi Note 13", "Redmi Note 14", "Redmi 14C"],
}

storage_options = ["64GB", "128GB", "256GB", "512GB"]


def generate_products(count=200):
    db = SessionLocal()

    try:
        # Get existing categories
        categories = db.query(Category).all()

        # Create any missing phone brand categories
        for brand in phone_models:
            existing = next(
                (category for category in categories
                 if category.name.lower() == brand.lower()),
                None
            )

            if existing is None:
                new_category = Category(
                    name=brand,
                    description=f"{brand} mobile phones"
                )
                db.add(new_category)
                categories.append(new_category)

        db.commit()

        # Reload categories after saving
        categories = db.query(Category).all()

        # Generate products
        products = []

        for _ in range(count):
            category = random.choice(categories)
            brand = category.name

            # Use the brand's models, or a fallback for other categories
            models = phone_models.get(brand, ["Smartphone"])
            model = random.choice(models)
            storage = random.choice(storage_options)

            name = f"{brand} {model} {storage}"

            price = Decimal(random.randint(100, 2500))

            is_sale = random.choice([True, False])

            sale_price = None
            if is_sale:
                discount = Decimal(random.randint(5, 25)) / Decimal("100")
                sale_price = (price * (1 - discount)).quantize(
                    Decimal("0.01")
                )

            product = Product(
                name=name,
                description=(
                    f"{brand} {model} smartphone with {storage} storage. "
                    f"{fake.sentence(nb_words=10)}"
                ),
                price=price,
                image=None,
                stock=random.randint(0, 50),
                is_sale=is_sale,
                sale_price=sale_price,
                category_id=category.id,
            )

            products.append(product)

        db.add_all(products)
        db.commit()

        print(f"Successfully generated {len(products)} products!")

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    generate_products(200)
