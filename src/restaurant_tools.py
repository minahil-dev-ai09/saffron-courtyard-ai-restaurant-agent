
"""Database-backed tools for the restaurant management assistant."""

from decimal import Decimal, InvalidOperation
from uuid import UUID

from sqlalchemy import select, or_
from pydantic_ai import RunContext

from src.dependencies import AgentDependencies
from src.models import Customer, MenuItem, Order, OrderItem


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


async def create_order(
    ctx: RunContext[AgentDependencies],
    customer_name: str,
    phone: str,
    order_type: str,
    items: list[dict],
    delivery_address: str = "",
    notes: str = "",
    customer_confirmed: bool = False,
) -> str:
    """Create an order only after explicit customer confirmation.

    Each item must contain:
    - item_code: menu item code
    - quantity: positive integer
    """

    if not customer_confirmed:
        return (
            "Order NOT placed. Show the customer the complete order "
            "summary and obtain explicit confirmation first."
        )

    if not customer_name.strip() or not phone.strip():
        return "Customer name and phone number are required."

    if order_type not in ("pickup", "delivery", "dine_in"):
        return "Invalid order type. Choose pickup, delivery or dine_in."

    if order_type == "delivery" and not delivery_address.strip():
        return "A delivery address is required."

    if not items:
        return "The order must contain at least one item."

    if order_type == "delivery":
        return (
            "Delivery order creation is not enabled in this version. "
            "Please complete the delivery fee and minimum-order check "
            "before enabling delivery orders."
        )

    order_lines = []
    total = Decimal("0")

    async with ctx.deps.db.session() as session:
        try:
            customer_result = await session.execute(
                select(Customer).where(Customer.phone == phone.strip())
            )
            customer = customer_result.scalar_one_or_none()

            if customer is None:
                customer = Customer(
                    full_name=customer_name.strip(),
                    phone=phone.strip(),
                )
                session.add(customer)
                await session.flush()

            for entry in items:
                if not isinstance(entry, dict):
                    return "Invalid order item format."

                item_code = str(entry.get("item_code", "")).strip()

                try:
                    quantity = int(entry.get("quantity", 0))
                except (TypeError, ValueError):
                    return f"Invalid quantity for item {item_code}."

                if not item_code or quantity < 1 or quantity > 20:
                    return (
                        f"Invalid item code or quantity for {item_code}. "
                        "Quantities must be between 1 and 20."
                    )

                result = await session.execute(
                    select(MenuItem).where(
                        MenuItem.item_code == item_code
                    )
                )
                menu_item = result.scalar_one_or_none()

                if menu_item is None:
                    return f"Menu item {item_code} was not found."

                if not menu_item.is_available:
                    return f"{menu_item.name} is currently unavailable."

                unit_price = Decimal(str(menu_item.price))
                line_total = unit_price * quantity
                total += line_total

                order_lines.append(
                        OrderItem(
        menu_item_id=menu_item.id,
        item_name=menu_item.name,
        quantity=quantity,
        unit_price=unit_price,
    )
)

            order = Order(
                customer_id=customer.id,
                status="confirmed",
                order_type=order_type,
                delivery_address=(
                    delivery_address.strip()
                    if order_type == "delivery"
                    else None
                ),
                notes=notes.strip() or None,
                total_amount=total,
            )

            order.items = order_lines
            session.add(order)

            await session.commit()
            await session.refresh(order)

            return (
                "ORDER SUCCESSFULLY PLACED!\n"
                f"Order ID: {order.id}\n"
                f"Customer: {customer.full_name}\n"
                f"Order type: {order.order_type}\n"
                f"Total: Rs. {total}\n"
                "Status: Confirmed"
            )

        except Exception:
            await session.rollback()
            raise


