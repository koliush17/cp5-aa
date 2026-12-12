from decimal import Decimal
from typing import final

from services.inventory.domain.exceptions import ErpUnavailableException, StockItemNotFoundException
from services.inventory.domain.quantity import Quantity
from services.inventory.infrastructure.acl._erp_client import ERP_STAN_DTO


@final
class ErpStockTranslator:
    @staticmethod
    def to_quantity(dto: ERP_STAN_DTO) -> Quantity:
        if dto.KOD_BL == -14:
            raise StockItemNotFoundException(dto.KOD_TOW)
        if dto.KOD_BL != 0:
            raise ErpUnavailableException(dto.KOD_BL)
        # "," is the ERP's decimal separator; parsed without depending on the system locale.
        return Quantity(int(Decimal(dto.ILOSC.replace(",", "."))))
