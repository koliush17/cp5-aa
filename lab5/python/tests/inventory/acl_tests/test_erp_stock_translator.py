import pytest

from services.inventory.domain.exceptions import (
    ErpUnavailableException,
    InvalidQuantityException,
    StockItemNotFoundException,
)
from services.inventory.domain.quantity import Quantity
from services.inventory.infrastructure.acl._erp_client import ERP_STAN_DTO
from services.inventory.infrastructure.acl._erp_stock_translator import ErpStockTranslator


def test_to_quantity_success_maps_comma_decimal_text_to_quantity():
    # Arrange
    dto = ERP_STAN_DTO("VIP", "12,00", 0)

    # Act
    quantity = ErpStockTranslator.to_quantity(dto)

    # Assert
    assert quantity == Quantity(12)


def test_to_quantity_zero_stock_is_valid():
    # Arrange
    dto = ERP_STAN_DTO("VIP", "0,00", 0)

    # Act
    quantity = ErpStockTranslator.to_quantity(dto)

    # Assert
    assert quantity == Quantity(0)


def test_to_quantity_error_14_raises_stock_item_not_found():
    # Arrange
    dto = ERP_STAN_DTO("VIP", "0,00", -14)

    # Act
    with pytest.raises(StockItemNotFoundException) as error:
        ErpStockTranslator.to_quantity(dto)

    # Assert
    assert (error.value.code, error.value.item_code) == ("stock_item_not_found", "VIP")


def test_to_quantity_unknown_error_code_raises_erp_unavailable():
    # Arrange
    dto = ERP_STAN_DTO("VIP", "0,00", -99)

    # Act
    with pytest.raises(ErpUnavailableException) as error:
        ErpStockTranslator.to_quantity(dto)

    # Assert
    assert (error.value.code, error.value.error_code) == ("erp_unavailable", -99)


def test_to_quantity_negative_quantity_raises_invalid_quantity():
    # Arrange
    dto = ERP_STAN_DTO("VIP", "-3,00", 0)

    # Act
    with pytest.raises(InvalidQuantityException) as error:
        ErpStockTranslator.to_quantity(dto)

    # Assert
    assert error.value.code == "invalid_quantity"
