from typing import final

from services.inventory.application.ports.erp_stock_port import IErpStockPort
from services.inventory.domain.quantity import Quantity
from services.inventory.infrastructure.acl._erp_client import LegacyErpAdapter
from services.inventory.infrastructure.acl._erp_stock_translator import ErpStockTranslator


@final
class ErpStockAcl(IErpStockPort):
    """Facade: the only way the application talks to the ERP."""

    def __init__(self, adapter: LegacyErpAdapter):
        self._adapter = adapter

    def get_stock(self, item_code: str) -> Quantity:
        return ErpStockTranslator.to_quantity(self._adapter.get_stock(item_code))
