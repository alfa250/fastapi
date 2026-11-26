from fastapi import FastAPI
from phoneshop.api.category import router as category_router
from phoneshop.api.product import router as product_router
from phoneshop.api.order import router as order_router

app = FastAPI(
    title="PhoneShop API",
    description="A REST API for managing a phone shop",
    version="1.0.0"
)
app.include_router(category_router)
app.include_router(product_router)
app.include_router(order_router)

@app.get("/")
def home():
    return {
        "message": "Welcome to PhoneShop API",
        "status": "Application is running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }
