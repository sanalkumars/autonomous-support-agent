
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.customer import Customer
from app.schemas.customers import CustomerCreate , CustomerUpdate
from sqlalchemy.exc import IntegrityError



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


async def update_customer(
    db: AsyncSession,
    customer_id: UUID,
    customer_data: CustomerUpdate,
) -> Customer | None:

    customer = await get_customer(db, customer_id)

    if customer is None:
        return None

    update_data = customer_data.model_dump(exclude_unset=True)

    if not update_data:
        raise ValueError("At least one field must be provided")

    if "name" in update_data and update_data["name"] is None:
        raise ValueError("Name cannot be null")

    if "email" in update_data and update_data["email"] is None:
        raise ValueError("Email cannot be null")

    for field, value in update_data.items():
        if field == "email":
            value = str(value)

        setattr(customer, field, value)

    try:
        await db.commit()
        await db.refresh(customer)

    except IntegrityError as exc:
        await db.rollback()
        raise ValueError("A customer with this email already exists") from exc

    except Exception:
        await db.rollback()
        raise

    return customer


async def delete_customer(
    db: AsyncSession,
    customer_id: UUID,
) -> bool:

    customer = await get_customer(db, customer_id)

    if customer is None:
        return False

    try:
        await db.delete(customer)
        await db.commit()

    except Exception:
        await db.rollback()
        raise

    return True
