import pytest

from framework.client_api import ClientAPI
from framework.config import get_settings


@pytest.fixture
def authenticated_client():
    settings = get_settings()
    client = ClientAPI(base_url=settings.base_url)
    try:
        reset_response = client.reset_state()
        assert reset_response.status_code == 200, (
            f"Reset failed with status {reset_response.status_code}: {reset_response.text}"
        )

        login_response = client.login(
            email=settings.user_email,
            password=settings.user_password,
        )
        assert login_response.status_code == 200, (
            f"Login failed with status {login_response.status_code}: {login_response.text}"
        )
        yield client
    finally:
        client.close()


class TestOrdersAPI:
    def test_create_order_decrements_product_stock(self, authenticated_client: ClientAPI):
        order_quantity = 2

        products_before_response = authenticated_client.get_products()
        assert products_before_response.status_code == 200
        assert isinstance(products_before_response.body, list)
        assert len(products_before_response.body) > 0

        target_product = products_before_response.body[0]
        product_id = target_product["id"]
        initial_stock = target_product["stock_quantity"]
        assert initial_stock >= order_quantity

        create_order_response = authenticated_client.create_order(
            product_id=product_id,
            quantity=order_quantity,
        )
        assert create_order_response.status_code == 201
        created_order = create_order_response.body
        assert isinstance(created_order, dict)
        assert created_order["product_id"] == product_id
        assert created_order["quantity"] == order_quantity
        assert created_order["status"] == "PENDING"
        created_order_id = created_order["id"]

        products_after_response = authenticated_client.get_products()
        assert products_after_response.status_code == 200
        updated_product = next(
            p for p in products_after_response.body if p["id"] == product_id
        )
        assert updated_product["stock_quantity"] == initial_stock - order_quantity

        orders_response = authenticated_client.get_orders()
        assert orders_response.status_code == 200
        assert isinstance(orders_response.body, list)
        matching_orders = [o for o in orders_response.body if o["id"] == created_order_id]
        assert len(matching_orders) == 1
        assert matching_orders[0]["product_id"] == product_id
        assert matching_orders[0]["quantity"] == order_quantity
