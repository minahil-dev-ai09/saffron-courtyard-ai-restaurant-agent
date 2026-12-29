
"""Database-backed tools for the restaurant management assistant."""

import re
from datetime import datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation
from uuid import UUID

from sqlalchemy import select, or_
from pydantic_ai import RunContext

from src.dependencies import AgentDependencies
from src.models import Customer, MenuItem, Order, OrderItem, Reservation



async def search_menu(
    ctx: RunContext[AgentDependencies],
    search_term: str = "",
    category: str | None = None,
    available_only: bool = True,
) -> str:
    """Search restaurant menu items, prices, allergens and availability."""

    async with ctx.deps.db.session() as session:
        query = select(MenuItem)

        if search_term.strip():
            term = f"%{search_term.strip()}%"

            query = query.where(
                or_(
                    MenuItem.name.ilike(term),
                    MenuItem.item_code.ilike(term),
                    MenuItem.description.ilike(term),
                    MenuItem.allergens.ilike(term),
                )
            )

        if category:
            query = query.where(
                MenuItem.category.ilike(f"%{category.strip()}%")
            )

        if available_only:
            query = query.where(MenuItem.is_available.is_(True))

        query = query.order_by(
            MenuItem.category,
            MenuItem.name,
        ).limit(30)

        result = await session.execute(query)
        items = result.scalars().all()

    if not items:
        return "No matching menu items were found."

    lines = ["Matching restaurant menu items:"]

    for item in items:
        availability = (
            "Available"
            if item.is_available
            else "Currently unavailable"
        )

        allergens = item.allergens or "Not specified"
        description = item.description or "No description provided"

        lines.append(
            f"- Code: {item.item_code or 'Not assigned'} | "
            f"Name: {item.name} | "
            f"Category: {item.category} | "
            f"Price: Rs. {item.price} | "
            f"Allergens listed: {allergens} | "
            f"Availability: {availability} | "
            f"Description: {description}"
        )

    lines.append(
        "\nAllergy notice: Listed allergens are provided for reference. "
        "The restaurant cannot guarantee any dish is allergen-free. "
        "Customers with allergies should consult the restaurant manager."
    )

    return "\n".join(lines)


async def _create_order(
    db,
    customer_name: str,
    phone: str,
    order_type: str,
    items: list[dict],
    delivery_address: str = '',
    notes: str = '',
    customer_confirmed: bool = False,
    email: str = '',
) -> str:
    """Create an order only after explicit customer confirmation.

    Each item must contain:
    - item_code: menu item code
    - quantity: positive integer
    """
    if not customer_confirmed:
        return 'Order NOT placed. Show the customer the complete order summary and obtain explicit confirmation first.'
    if not customer_name.strip() or not phone.strip():
        return 'Customer name and phone number are required.'
    if order_type not in ('pickup', 'delivery', 'dine_in'):
        return 'Invalid order type. Choose pickup, delivery or dine_in.'
    if order_type == 'delivery' and (not delivery_address.strip()):
        return 'A delivery address is required.'
    if not items:
        return 'The order must contain at least one item.'
    order_lines = []
    total = Decimal('0')
    async with db.session() as session:
        try:
            customer_result = await session.execute(select(Customer).where(Customer.phone == phone.strip()))
            customer = customer_result.scalar_one_or_none()
            if customer is None:
                customer = Customer(
                    full_name=customer_name.strip(),
                    phone=phone.strip(),
                    email=email.strip() or None,
                )
                session.add(customer)
                await session.flush()
            elif email.strip():
                customer.email = email.strip()
            for entry in items:
                if not isinstance(entry, dict):
                    return 'Invalid order item format.'
                item_code = str(entry.get('item_code', '')).strip()
                try:
                    quantity = int(entry.get('quantity', 0))
                except (TypeError, ValueError):
                    return f'Invalid quantity for item {item_code}.'
                if not item_code or quantity < 1 or quantity > 20:
                    return f'Invalid item code or quantity for {item_code}. Quantities must be between 1 and 20.'
                result = await session.execute(select(MenuItem).where(MenuItem.item_code == item_code))
                menu_item = result.scalar_one_or_none()
                if menu_item is None:
                    return f'Menu item {item_code} was not found.'
                if not menu_item.is_available:
                    return f'{menu_item.name} is currently unavailable.'
                unit_price = Decimal(str(menu_item.price))
                line_total = unit_price * quantity
                total += line_total
                order_lines.append(OrderItem(menu_item_id=menu_item.id, item_name=menu_item.name, quantity=quantity, unit_price=unit_price))
            order = Order(customer_id=customer.id, status='confirmed', order_type=order_type, delivery_address=delivery_address.strip() if order_type == 'delivery' else None, notes=notes.strip() or None, total_amount=total)
            order.items = order_lines
            session.add(order)
            await session.commit()
            await session.refresh(order)
            return f'ORDER SUCCESSFULLY PLACED!\nOrder ID: {order.id}\nCustomer: {customer.full_name}\nOrder type: {order.order_type}\nTotal: Rs. {total}\nStatus: Confirmed'
        except Exception:
            await session.rollback()
            raise

async def create_order(
    ctx: RunContext[AgentDependencies],
    customer_name: str,
    phone: str,
    order_type: str,
    items: list[dict],
    delivery_address: str = "",
    notes: str = "",
    customer_confirmed: bool = False,
    email: str = "",
) -> str:
    """AI tool wrapper for creating an order."""
    return await _create_order(
        ctx.deps.db,
        customer_name,
        phone,
        order_type,
        items,
        delivery_address,
        notes,
        customer_confirmed,
        email,
    )

async def _create_reservation(
    db,
    customer_name: str,
    phone: str,
    reservation_date: str,
    reservation_time: str,
    guest_count: int,
    email: str = "",
    special_requests: str = "",
    customer_confirmed: bool = False,
) -> str:
    """Create a restaurant reservation with automatic table assignment.

    Date format: YYYY-MM-DD
    Time format: HH:MM (24-hour)
    """

    if not customer_confirmed:
        return (
            "Reservation NOT created. First show the customer "
            "the booking details and obtain explicit confirmation."
        )

    if not customer_name.strip() or not phone.strip():
        return "Customer name and phone number are required."

    email = (email or "").strip().lower()
    if email and not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        return "Please provide a valid email address." 

    if not 1 <= guest_count <= 30:
        return "Reservations are accepted for 1 to 30 guests."

    try:
        requested_date = datetime.strptime(
            reservation_date, "%Y-%m-%d"
        ).date()
        requested_time = datetime.strptime(
            reservation_time, "%H:%M"
        ).time()
    except ValueError:
        return (
            "Invalid date or time. Use YYYY-MM-DD for the date "
            "and HH:MM (24-hour format) for the time."
        )

    # Karachi local time
    from zoneinfo import ZoneInfo
    karachi = ZoneInfo("Asia/Karachi")

    now = datetime.now(karachi)
    booking_at = datetime.combine(
        requested_date, requested_time, tzinfo=karachi
    )

    if booking_at <= now:
        return "Please choose a future reservation time."

    if booking_at > now + timedelta(days=30):
        return "Reservations can only be made up to 30 days in advance."

    # Restaurant hours: Saturday-Thursday 12 PM-11 PM,
    # Friday 2 PM-11 PM. Last reservation starts at 9:30 PM.
    weekday = booking_at.weekday()

    opening_time = (
        datetime.strptime("14:00", "%H:%M").time()
        if weekday == 4
        else datetime.strptime("12:00", "%H:%M").time()
    )

    closing_time = datetime.strptime("23:00", "%H:%M").time()
    last_booking_time = datetime.strptime("21:30", "%H:%M").time()

    if not (
        opening_time <= requested_time <= last_booking_time
        and requested_time < closing_time
    ):
        return (
            "The requested time is outside reservation hours. "
            f"Reservations start from {opening_time.strftime('%I:%M %p')} "
            "and the last reservation starts at 9:30 PM."
        )

    # Demo table capacities. Adjust if actual restaurant capacities differ.
    table_capacities = {
        1: 2, 2: 2,
        3: 4, 4: 4, 5: 4, 6: 4,
        7: 6, 8: 6,
        9: 8, 10: 8,
    }

    suitable_tables = [
        table_no
        for table_no, capacity in table_capacities.items()
        if capacity >= guest_count
    ]

    if not suitable_tables:
        return (
            "No suitable table is available for this party size. "
            "Please contact the restaurant manager for parties "
            "requiring special arrangements."
        )

    duration = timedelta(minutes=90)
    requested_end = booking_at + duration

    async with db.session() as session:
        try:
            customer_result = await session.execute(
                select(Customer).where(Customer.phone == phone.strip())
            )
            customer = customer_result.scalar_one_or_none()

            if email:
                email_result = await session.execute(
                    select(Customer).where(
                        Customer.email == email,
                        Customer.phone != phone.strip(),
                    )
                )
                if email_result.scalar_one_or_none():
                    return "This email address is already registered with a different phone number."

            if customer is None:
                customer = Customer(
                    full_name=customer_name.strip(),
                    phone=phone.strip(),
                    email=email or None,
                )
                session.add(customer)
                await session.flush()
            else:
                customer.full_name = customer_name.strip()
                if email:
                    customer.email = email

            # Fetch reservations on the same date that are not cancelled.
            day_start = datetime.combine(
                requested_date,
                datetime.min.time(),
                tzinfo=karachi,
            )
            day_end = day_start + timedelta(days=1)

            result = await session.execute(
                select(Reservation).where(
                    Reservation.reservation_at >= day_start,
                    Reservation.reservation_at < day_end,
                    Reservation.status.in_(
                        ["pending", "confirmed", "seated"]
                    ),
                )
            )
            existing_reservations = result.scalars().all()

            # A table is occupied if its existing 90-minute
            # reservation overlaps the requested 90-minute period.
            occupied_tables = set()

            for reservation in existing_reservations:
                existing_start = reservation.reservation_at
                if existing_start.tzinfo is None:
                    existing_start = existing_start.replace(
                        tzinfo=karachi
                    )

                existing_end = existing_start + duration

                if (
                    booking_at < existing_end
                    and requested_end > existing_start
                ):
                    if reservation.table_no is not None:
                        occupied_tables.add(reservation.table_no)

            assigned_table = next(
                (
                    table_no
                    for table_no in sorted(suitable_tables)
                    if table_no not in occupied_tables
                ),
                None,
            )

            if assigned_table is None:
                alternatives = []

                for offset in (30, 60, 90, 120):
                    alternative = booking_at + timedelta(minutes=offset)

                    if alternative.time() > last_booking_time:
                        continue

                    alternative_occupied = set()

                    for reservation in existing_reservations:
                        existing_start = reservation.reservation_at
                        if existing_start.tzinfo is None:
                            existing_start = existing_start.replace(
                                tzinfo=karachi
                            )

                        existing_end = existing_start + duration

                        if (
                            alternative < existing_end
                            and alternative + duration > existing_start
                            and reservation.table_no is not None
                        ):
                            alternative_occupied.add(
                                reservation.table_no
                            )

                    free_table = next(
                        (
                            table_no
                            for table_no in sorted(suitable_tables)
                            if table_no not in alternative_occupied
                        ),
                        None,
                    )

                    if free_table is not None:
                        alternatives.append(
                            alternative.strftime("%I:%M %p")
                        )

                if alternatives:
                    return (
                        "Sorry, no suitable table is available at "
                        f"{booking_at.strftime('%I:%M %p')}. "
                        "Available alternative times include: "
                        + ", ".join(alternatives)
                        + ". Would you like one of these?"
                    )

                return (
                    "Sorry, all suitable tables are booked at this time. "
                    "Please try another date or contact the restaurant."
                )

            reservation = Reservation(
                customer_id=customer.id,
                reservation_at=booking_at,
                guest_count=guest_count,
                table_no=assigned_table,
                status="confirmed",
                special_requests=special_requests.strip() or None,
            )

            session.add(reservation)
            await session.commit()
            await session.refresh(reservation)

            return (
                "RESERVATION SUCCESSFULLY CONFIRMED!\n"
                f"Reservation ID: {reservation.id}\n"
                f"Customer: {customer.full_name}\n"
                f"Date: {booking_at.strftime('%d %B %Y')}\n"
                f"Time: {booking_at.strftime('%I:%M %p')}\n"
                f"Guests: {guest_count}\n"
                f"Assigned Table: {assigned_table}\n"
                "Duration: 90 minutes\n"
                f"Email: {email}\n"
                "Status: Confirmed"
            )

        except Exception:
            await session.rollback()
            raise

async def create_reservation(
    ctx: RunContext[AgentDependencies],
    customer_name: str,
    phone: str,
    reservation_date: str,
    reservation_time: str,
    guest_count: int,
    email: str = "",
    special_requests: str = "",
    customer_confirmed: bool = False,
) -> str:
    """AI tool wrapper for creating a restaurant reservation."""
    return await _create_reservation(
        ctx.deps.db,
        customer_name,
        phone,
        reservation_date,
        reservation_time,
        guest_count,
        email,
        special_requests,
        customer_confirmed,
    )
