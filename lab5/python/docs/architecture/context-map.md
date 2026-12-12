# Context map

Inventory (downstream, our model) ← ACL → legacy ERP (upstream, foreign model).

## Port contract (`services/inventory/application/ports/erp_stock_port.py`)
- `IErpStockPort.get_stock(item_code: str) -> Quantity` — uses only domain types.
- Exceptions (all `DomainException`): `StockItemNotFoundException` (`stock_item_not_found`), `ErpUnavailableException` (`erp_unavailable`), `InvalidQuantityException` (`invalid_quantity`).

## ACL classes (`services/inventory/infrastructure/acl/`, private `_*.py` modules)
`LegacyErpAdapter` (I/O with ERP, returns `ERP_STAN_DTO`) → `ErpStockTranslator` (pure mapping) → `ErpStockAcl` (facade implementing the port).

## Mapping table (`ErpStockTranslator.to_quantity`)
| Foreign field / code (`ERP_STAN_DTO`) | Foreign type | Our type | Rule |
|---|---|---|---|
| `ILOSC` (e.g. `"12,00"`) | `str` | `Quantity` (value object) | `,` → `.`, `Decimal`, whole number; never system locale |
| `ILOSC` negative (e.g. `"-3,00"`) | `str` | `InvalidQuantityException` | raised by `Quantity` |
| `KOD_BL == 0` | `int` | success | no exception |
| `KOD_BL == -14` | `int` | `StockItemNotFoundException` | item code `KOD_TOW` in message |
| `KOD_BL` other `!= 0` | `int` | `ErpUnavailableException` | code only in message |
