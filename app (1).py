from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

app = FastAPI(title="Product Service")
products = {}  # in-memory storage


class Product(BaseModel):
    id: int = Field(gt=0)
    name: str = Field(min_length=1)
    price: float = Field(gt=0)
    category: str = Field(min_length=1)
    availability: bool
    region: str = Field(min_length=1)

    model_config = {"json_schema_extra": {"examples": [{
        "id": 101, "name": "Wireless Headphones", "price": 129.99,
        "category": "Electronics", "availability": True, "region": "US-East"}]}}


@app.exception_handler(RequestValidationError)
def invalid_input(request: Request, exc: RequestValidationError):
    details = [{"field": str(e["loc"][-1]), "message": e["msg"]} for e in exc.errors()]
    return JSONResponse(status_code=400, content={"error": "Bad Request", "details": details})


@app.exception_handler(Exception)
def server_error(request: Request, exc: Exception):
    return JSONResponse(status_code=500, content={"error": "Internal Server Error"})


def find(product_id: int):
    if product_id not in products:
        raise HTTPException(404, "Product not found")
    return products[product_id]


@app.get("/")
def health():
    return {"service": "Product Service", "status": "running"}


@app.get("/products")
def list_products():
    return list(products.values())


@app.get("/products/{product_id}")
def get_product(product_id: int):
    return find(product_id)


@app.post("/products", status_code=201)
def create_product(product: Product):
    if product.id in products:
        raise HTTPException(400, "Product id already exists")
    products[product.id] = product
    return product


@app.put("/products/{product_id}")
def update_product(product_id: int, product: Product):
    find(product_id)
    if product.id != product_id:
        raise HTTPException(400, "id in body must match id in URL")
    products[product_id] = product
    return product


@app.delete("/products/{product_id}", status_code=204)
def delete_product(product_id: int):
    find(product_id)
    del products[product_id]
    return Response(status_code=204)
