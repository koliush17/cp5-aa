from dataclasses import dataclass
from typing import final


@dataclass(frozen=True)
class ERP_STAN_DTO:
    KOD_TOW: str  # item code
    ILOSC: str  # quantity as locale text, e.g. "12,00"
    KOD_BL: int  # error code: 0 = ok, -14 = item not found


@final
class LegacyErpAdapter:
    """Stand-in for the legacy ERP: returns a fixed answer instead of calling it."""

    def get_stock(self, item_code: str) -> ERP_STAN_DTO:
        return ERP_STAN_DTO(item_code, "12,00", 0)
