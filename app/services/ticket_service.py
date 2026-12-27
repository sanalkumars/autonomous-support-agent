from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.customer import Customer
from app.models.ticket import Ticket
from app.schemas.tickets import TicketCreate, TicketUpdate


ALLOWED_STATUSES = {
    "open",
    "in_progress",
    "resolved",
    "closed",
}

ALLOWED_PRIORITIES = {
    "low",
    "medium",
    "high",
    "urgent",
}


# CREATE TICKET
async def create_ticket(
    db: AsyncSession,
    ticket_data: TicketCreate,
) -> Ticket:

    result = await db.execute(
        select(Customer).where(
            Customer.id == ticket_data.customer_id
        )
    )

    customer = result.scalar_one_or_none()

    if customer is None:
        raise ValueError("Customer not found")

    new_ticket = Ticket(
        customer_id=ticket_data.customer_id,
        subject=ticket_data.subject,
        description=ticket_data.description,
    )

    db.add(new_ticket)

    try:
        await db.commit()
        await db.refresh(new_ticket)
    except Exception:
        await db.rollback()
        raise

    return new_ticket


# GET SINGLE TICKET
async def get_ticket(
    db: AsyncSession,
    ticket_id: UUID,
) -> Ticket | None:

    result = await db.execute(
        select(Ticket).where(Ticket.id == ticket_id)
    )

    return result.scalar_one_or_none()


# GET ALL TICKETS
async def get_tickets(
    db: AsyncSession,
    skip: int = 0,
    limit: int = 20,
) -> list[Ticket]:

    result = await db.execute(
        select(Ticket)
        .order_by(Ticket.created_at.desc())
        .offset(skip)
        .limit(limit)
    )

    return list(result.scalars().all())


# UPDATE TICKET
async def update_ticket(
    db: AsyncSession,
    ticket_id: UUID,
    ticket_data: TicketUpdate,
) -> Ticket | None:

    ticket = await get_ticket(db, ticket_id)

    if ticket is None:
        return None

    update_data = ticket_data.model_dump(exclude_unset=True)

    if not update_data:
        raise ValueError("No fields provided for update")

    # Validate fields that cannot be null
    for field in ("subject", "description", "status", "priority"):
        if field in update_data and update_data[field] is None:
            raise ValueError(f"{field} cannot be null")

    # Validate ticket status
    if (
        "status" in update_data
        and update_data["status"] not in ALLOWED_STATUSES
    ):
        raise ValueError("Invalid ticket status")

    # Validate ticket priority
    if (
        "priority" in update_data
        and update_data["priority"] not in ALLOWED_PRIORITIES
    ):
        raise ValueError("Invalid ticket priority")

    for field, value in update_data.items():
        setattr(ticket, field, value)

    try:
        await db.commit()
        await db.refresh(ticket)
    except Exception:
        await db.rollback()
        raise

    return ticket


# DELETE TICKET
async def delete_ticket(
    db: AsyncSession,
    ticket_id: UUID,
) -> bool:

    ticket = await get_ticket(db, ticket_id)

    if ticket is None:
        return False

    try:
        await db.delete(ticket)
        await db.commit()
    except Exception:
        await db.rollback()
        raise

    return True