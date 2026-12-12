# TicketCategory lifecycle

```mermaid
stateDiagram-v2
    [*] --> Empty: CreateTicketCategoryCommand
    Empty --> Reserved: ReserveTicketsCommand
    Reserved --> Reserved: ReserveTicketsCommand
    Empty --> [*]: DeleteTicketCategoryCommand
```

`Reserved --> [*]` is forbidden (`CategoryHasReservationsException`).
