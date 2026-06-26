from fastapi import Depends, FastAPI, HTTPException, status
from sqlalchemy.orm import Session

from .auth import require_api_key
from .database import Base, engine, get_db
from .models import Order
from .schemas import OrderCreate, OrderResponse

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="ERP Orders API",
    description="API CRUD dla zamówień. Autoryzacja nagłówkiem X-API-KEY.",
    version="1.0.0",
)


@app.get("/health", tags=["system"])
def health():
    return {"status": "ok"}


@app.get(
    "/orders",
    response_model=list[OrderResponse],
    tags=["orders"],
    dependencies=[Depends(require_api_key)],
)
def list_orders(db: Session = Depends(get_db)):
    return db.query(Order).order_by(Order.id).all()


@app.get(
    "/orders/{order_id}",
    response_model=OrderResponse,
    tags=["orders"],
    dependencies=[Depends(require_api_key)],
)
def get_order(order_id: int, db: Session = Depends(get_db)):
    order = db.get(Order, order_id)
    if order is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Zamówienie o id={order_id} nie istnieje",
        )
    return order


@app.post(
    "/orders",
    response_model=OrderResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["orders"],
    dependencies=[Depends(require_api_key)],
)
def create_order(payload: OrderCreate, db: Session = Depends(get_db)):
    order = Order(
        customer=payload.customer,
        product=payload.product,
        quantity=payload.quantity,
        status=payload.status.value,
    )
    db.add(order)
    db.commit()
    db.refresh(order)
    return order
