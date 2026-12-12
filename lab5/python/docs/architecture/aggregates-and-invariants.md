# Aggregates and invariants (Inventory)

## TicketCategory (aggregate root)
- Fields: `id`, `name`, `capacity`, `reservations` (read-only), computed `reserved`, `available`.
- Invariant: `capacity > 0` → else `InvalidQuantityException`.
- `reserve(quantity)`: `quantity > 0` (`InvalidQuantityException`) and `quantity <= available` (`InsufficientCapacityException`).
- `ensure_deletable()`: no reservations → else `CategoryHasReservationsException`.

## Value objects
- `Quantity(value)` — immutable, `value >= 0` → else `InvalidQuantityException`.

## Given–When–Then
- Given capacity 10, when reserve 11, then `InsufficientCapacityException`.
- Given a category with a reservation, when deleted, then `CategoryHasReservationsException`.
