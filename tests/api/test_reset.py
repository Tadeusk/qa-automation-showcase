import pytest

from framework.client_api import ClientAPI
from framework.config import get_settings


@pytest.fixture
def client():
    settings = get_settings()
    api_client = ClientAPI(base_url=settings.base_url)
    try:
        yield api_client
    finally:
        api_client.close()


class TestResetAPI:
    def test_reset_state_restores_default_products(self, client: ClientAPI):
        settings = get_settings()

        reset_response = client.reset_state()
        assert reset_response.status_code == 200
        assert isinstance(reset_response.body, dict)
        assert reset_response.body.get("status") == "success"
        assert reset_response.body.get("seeded") == {"users": 2, "products": 3}

        login_response = client.login(
            email=settings.user_email,
            password=settings.user_password,
        )
        assert login_response.status_code == 200

        products_response = client.get_products()
        assert products_response.status_code == 200
        assert isinstance(products_response.body, list)
        assert [p["sku"] for p in products_response.body] == [
            "PROD-001",
            "PROD-002",
            "PROD-003",
        ]
