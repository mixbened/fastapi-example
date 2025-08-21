import asyncio

from sqlmodel import Session, select

from app.database import get_session
from app.stock_exchange import place_order
from app.types import Order, OrderStatus


async def order_worker(poll_interval: int = 2):
    print("Starting Worker...")
    while True:
        await asyncio.sleep(poll_interval)
        session = next(get_session())
        stmt = select(Order).where(Order.status == OrderStatus.OPEN)
        orders = session.exec(stmt).all()

        for order in orders:
            try:
                print(f"Processing order {order.id} ...")
                session = await execute_order(order, session)
                session.commit()
                print(f"Order {order.id} executed ✅")
            except Exception as e:
                session.commit()
                print(f"Failed to execute order {order.id}: {e}")


async def execute_order(order: Order, session: Session):
    loop = asyncio.get_running_loop()
    await loop.run_in_executor(None, place_order, order)
    order.status = OrderStatus.PLACED
    session.add(order)
    return session
