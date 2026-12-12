from abc import ABC, abstractmethod

from services.inventory.domain.quantity import Quantity


class IErpStockPort(ABC):
    @abstractmethod
    def get_stock(self, item_code: str) -> Quantity: ...
