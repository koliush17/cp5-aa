import pytest

from services.inventory.domain.exceptions import (
    CategoryHasReservationsException,
    InsufficientCapacityException,
    InvalidQuantityException,
)
from services.inventory.domain.ticket_category import TicketCategory


def test_constructor_valid_data_starts_with_all_tickets_available():
    # Act
    category = TicketCategory("VIP", 100)

    # Assert
    assert (category.name, category.capacity) == ("VIP", 100)
    assert (category.reserved, category.available) == (0, 100)


def test_reserve_valid_quantity_reduces_available_tickets():
    # Arrange
    category = TicketCategory("VIP", 100)

    # Act
    category.reserve(30)

    # Assert
    assert (category.reserved, category.available) == (30, 70)


def test_reserve_valid_quantity_adds_reservation_with_that_quantity():
    # Arrange
    category = TicketCategory("VIP", 100)

    # Act
    reservation_id = category.reserve(3)

    # Assert
    [reservation] = category.reservations
    assert (reservation.id, reservation.quantity) == (reservation_id, 3)


def test_reserve_exactly_all_available_succeeds():
    # Arrange
    category = TicketCategory("VIP", 10)

    # Act
    category.reserve(10)

    # Assert
    assert category.available == 0


def test_reserve_more_than_available_raises_insufficient_capacity():
    # Arrange
    category = TicketCategory("VIP", 10)
    category.reserve(8)

    # Act
    with pytest.raises(InsufficientCapacityException) as error:
        category.reserve(5)

    # Assert
    assert (error.value.requested, error.value.available) == (5, 2)
    assert category.reserved == 8


@pytest.mark.parametrize("quantity", [0, -1, -100])
def test_reserve_zero_or_negative_quantity_raises_invalid_quantity(quantity):
    # Arrange
    category = TicketCategory("VIP", 10)

    # Act
    with pytest.raises(InvalidQuantityException) as error:
        category.reserve(quantity)

    # Assert
    assert error.value.quantity == quantity


@pytest.mark.parametrize("capacity", [0, -5])
def test_constructor_zero_or_negative_capacity_raises_invalid_quantity(capacity):
    # Act
    with pytest.raises(InvalidQuantityException) as error:
        TicketCategory("VIP", capacity)

    # Assert
    assert error.value.quantity == capacity


def test_ensure_deletable_with_reservation_raises_category_has_reservations():
    # Arrange
    category = TicketCategory("VIP", 10)
    category.reserve(1)

    # Act
    with pytest.raises(CategoryHasReservationsException) as error:
        category.ensure_deletable()

    # Assert
    assert error.value.code == "category_has_reservations"


def test_ensure_deletable_without_reservations_succeeds():
    # Arrange
    category = TicketCategory("VIP", 10)

    # Act and Assert
    category.ensure_deletable()
