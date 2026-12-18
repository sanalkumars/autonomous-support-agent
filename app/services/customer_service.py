
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.customer import Customer
from app.schemas.customers import CustomerCreate


async def create_customer(
    db: AsyncSession,
    customer_data: CustomerCreate,
) -> Customer:

    # Check whether the email already exists
    result = await db.execute(
        select(Customer).where(
            Customer.email == str(customer_data.email)
        )
    )

    existing_customer = result.scalar_one_or_none()

    if existing_customer:
        raise ValueError("Customer with this email already exists")

    # Create a new customer object
    new_customer = Customer(
        name=customer_data.name,
        email=str(customer_data.email),
        phone=customer_data.phone,
    )

    db.add(new_customer)

    try:
        await db.commit()
        await db.refresh(new_customer)

    except Exception:
        await db.rollback()
        raise

    return new_customer




async def get_customer(
    db: AsyncSession,
    customer_id: UUID,
) -> Customer | None:

    result = await db.execute(
        select(Customer).where(
            Customer.id == customer_id
        )
    )

    return result.scalar_one_or_none()



async def get_customers(
    db: AsyncSession,
    skip: int = 0,
    limit: int = 20,
) -> list[Customer]:

    result = await db.execute(
        select(Customer)
        .order_by(Customer.created_at.desc())
        .offset(skip)
        .limit(limit)
    )

    return list(result.scalars().all())
