from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import List, Optional
from fastapi import Query

app = FastAPI(title="Task 3.2")


class Product(BaseModel):
    product_id: int
    name: str
    category: str
    price: float


sample_products = [
    Product(product_id=123, name="Smartphone", category="Electronics", price=599.99),
    Product(product_id=456, name="Phone Case", category="Accessories", price=19.99),
    Product(product_id=789, name="Iphone", category="Electronics", price=1299.99),
    Product(product_id=101, name="Headphones", category="Accessories", price=99.99),
    Product(product_id=202, name="Smartwatch", category="Electronics", price=299.99),
]


@app.get("/product/{product_id}", response_model=Product)
async def get_product(product_id: int):
    for product in sample_products:
        if product.product_id == product_id:
            return product
    raise HTTPException(status_code=404, detail="Product not found")


@app.get("/products/search", response_model=List[Product])
async def search_products(
    keyword: str,
    category: Optional[str] = None,
    limit: int = Query(default=10, gt=0, le=50)
):
    results = [
        product for product in sample_products
        if keyword.lower() in product.name.lower()
    ]

    if category:
        results = [
            product for product in results
            if product.category.lower() == category.lower()
        ]

    return results[:limit]