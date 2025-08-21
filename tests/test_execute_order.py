from unittest.mock import MagicMock, patch

import pytest as pytest

from app.types import Order, OrderStatus
from app.worker import execute_order


@pytest.mark.asyncio
async def test_execute_order_and_calls_place_order():
    order = Order(id=1, status=OrderStatus.OPEN)
    fake_session = MagicMock()
    fake_session.add = MagicMock()

    with patch("app.stock_exchange.place_order") as mock_place_order:
        mock_place_order.return_value = None
        await execute_order(order, fake_session)
        assert order.status == OrderStatus.PLACED
