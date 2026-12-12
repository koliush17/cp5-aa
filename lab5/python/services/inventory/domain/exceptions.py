from uuid import UUID


class DomainException(Exception):
    """Abstract base class for broken business rules."""

    def __init__(self, code: str, message: str):
        if type(self) is DomainException:
            raise TypeError("DomainException is abstract")
        super().__init__(message)
        self.code = code
        self.message = message


class InsufficientCapacityException(DomainException):
    def __init__(self, requested: int, available: int):
        super().__init__(
            "insufficient_capacity",
            f"Requested {requested} tickets, but only {available} are available.",
        )
        self.requested = requested
        self.available = available


class InvalidQuantityException(DomainException):
    def __init__(self, quantity: int):
        super().__init__(
            "invalid_quantity", f"Quantity must be greater than zero, but was {quantity}."
        )
        self.quantity = quantity


class TicketCategoryNotFoundException(DomainException):
    def __init__(self, category_id: UUID):
        super().__init__("ticket_category_not_found", f"Ticket category {category_id} was not found.")
        self.category_id = category_id


class CategoryHasReservationsException(DomainException):
    def __init__(self, category_id: UUID):
        super().__init__(
            "category_has_reservations", f"Ticket category {category_id} has reservations."
        )
        self.category_id = category_id


class StockItemNotFoundException(DomainException):
    def __init__(self, item_code: str):
        super().__init__("stock_item_not_found", f"Stock item {item_code} was not found.")
        self.item_code = item_code


class ErpUnavailableException(DomainException):
    def __init__(self, error_code: int):
        super().__init__("erp_unavailable", f"ERP failed with error code {error_code}.")
        self.error_code = error_code
