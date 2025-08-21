import asyncio
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Query
from sqlmodel import Session, select

from app.database import create_db_and_tables, get_session
from app.types import CreateOrderModel, CreateOrderResponseModel, Order
from app.worker import order_worker

app = FastAPI()


@app.on_event("startup")
def on_startup():
    create_db_and_tables()
    asyncio.create_task(order_worker())


@app.post(
    "/orders",
    status_code=201,
    response_model=CreateOrderResponseModel,
    response_model_by_alias=True,
)
async def create_order(
    model: CreateOrderModel, session: Session = Depends(get_session)
):
    try:
        order = Order(
            type=model.type_,
            side=model.side,
            instrument=model.instrument,
            limit_price=model.limit_price,
            quantity=model.quantity,
        )
        session.add(order)
        session.commit()
        session.refresh(order)
    except:
        raise HTTPException(
            status_code=500, detail="Internal server error while placing the order"
        )
    return order


@app.get("/orders")
def read_heroes(
    session: Session = Depends(get_session),
    offset: int = 0,
    limit: Annotated[int, Query(le=100)] = 100,
) -> list[Order]:
    # TODO: move this to repository or service
    orders = session.exec(select(Order).offset(offset).limit(limit)).all()
    return orders
