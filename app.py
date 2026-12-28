
import asyncio
import html

import streamlit as st
from sqlalchemy import select, or_
from sqlalchemy.orm import selectinload

from src.database import create_database_manager
from src.models import MenuItem, Customer, Complaint, Order, Reservation

from src.agent import create_agent
from src.dependencies import create_dependencies
from src.settings import get_settings
from src.restaurant_tools import _create_reservation, _create_order


# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="Saffron Courtyard | Karachi",
    page_icon="âœ¦",
    layout="wide",
    initial_sidebar_state="collapsed",
)


# ============================================================
# DATABASE
# ============================================================

async def load_menu():
    db = create_database_manager()

    try:
        async with db.session() as session:
            result = await session.execute(
                select(MenuItem).order_by(
                    MenuItem.category,
                    MenuItem.name
                )
            )
            return result.scalars().all()

    finally:
        await db.close()


def get_menu_items():
    return asyncio.run(load_menu())


# ============================================================
# GEMINI AI ASSISTANT
# ============================================================

async def get_ai_response(user_input, history):
    settings = get_settings()
    agent = create_agent(settings)

    async with create_dependencies(settings) as deps:
        result = await agent.run(
            user_input,
            deps=deps,
            message_history=history
        )

        return result.output, result.all_messages()


def ask_ai(user_input, history):
    return asyncio.run(
        get_ai_response(user_input, history)
    )




# ============================================================
# SESSION STATE
# ============================================================

if "page" not in st.session_state:
    st.session_state.page = "Home"


# ============================================================
# CUSTOM CSS - ORIGINAL DESIGN PRESERVED
# ============================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Playfair+Display:wght@400;500;600;700&display=swap');

:root {
    --bg: #090908;
    --panel: #151513;
    --gold: #c99a45;
    --gold-light: #e0b765;
    --ivory: #f5f0e8;
    --muted: #b7b0a5;
    --line: #403322;
}

.stApp {
    background: var(--bg);
    color: var(--ivory);
    font-family: 'DM Sans', sans-serif;
}

.block-container {
    max-width: 1320px;
    padding: 1.15rem 2rem 2rem;
}

header[data-testid="stHeader"] { background: transparent; }
#MainMenu, footer { visibility: hidden; }

h1, h2, h3 {
    font-family: 'Playfair Display', serif !important;
    color: var(--ivory) !important;
}

p { color: var(--muted); line-height: 1.7; }

.brand-name {
    color: var(--gold-light);
    font-family: 'Playfair Display', serif;
    font-size: 27px;
    letter-spacing: 4px;
    line-height: 1.05;
}

.brand-sub {
    color: #b9b0a2;
    font-size: 9px;
    letter-spacing: 2px;
    margin-top: 7px;
}

.gold-label {
    color: var(--gold-light);
    font-size: 11px;
    font-weight: 600;
    letter-spacing: 3px;
    text-transform: uppercase;
}

.hero {
    position: relative;
    min-height: 475px;
    overflow: hidden;
    border: 1px solid #392c1d;
    border-radius: 3px;
    display: flex;
    align-items: center;
    padding: 44px;
    background:
        linear-gradient(90deg,
            rgba(7,7,6,.97) 0%,
            rgba(7,7,6,.91) 30%,
            rgba(7,7,6,.54) 58%,
            rgba(7,7,6,.20) 100%),
        url("https://images.unsplash.com/photo-1517248135467-4c7edcad34c4?w=1800&q=90");
    background-size: cover;
    background-position: center;
}

.hero-copy {
    position: relative;
    z-index: 2;
    max-width: 510px;
}

.hero h1 {
    font-size: clamp(43px, 5.2vw, 70px);
    line-height: 1.02;
    font-weight: 500;
    margin: 18px 0 22px;
}

.hero h1 .gold { color: var(--gold-light); }

.hero-copy p {
    max-width: 420px;
    font-size: 14px;
    color: #d0c8bc;
}

.hero-food {
    position: absolute;
    z-index: 1;
    width: 56%;
    height: 100%;
    right: -1%;
    top: 0;
    object-fit: cover;
    object-position: center;
    opacity: .96;
    -webkit-mask-image: linear-gradient(90deg, transparent 0%, black 24%, black 100%);
    mask-image: linear-gradient(90deg, transparent 0%, black 24%, black 100%);
}

.hero-divider {
    width: 330px;
    height: 1px;
    background: linear-gradient(90deg, var(--gold), transparent);
    margin: 22px 0;
}

.section-rule {
    border: 0;
    border-top: 1px solid var(--line);
    margin: 30px 0 24px;
}

.section-title {
    font-family: 'Playfair Display', serif;
    font-size: 34px;
    color: var(--ivory);
    margin: 4px 0;
}

.section-subtitle {
    color: var(--muted);
    font-size: 13px;
    margin-bottom: 16px;
}

.dish-card {
    background: #121210;
    border: 1px solid #443729;
    border-radius: 11px;
    overflow: hidden;
    height: 100%;
}

.dish-card img {
    display: block;
    width: 100%;
    height: 190px;
    object-fit: cover;
}

.dish-body {
    padding: 15px 17px 17px;
    display: flex;
    flex-direction: column;
    flex: 1;
}

.dish-card {
    display: flex;
    flex-direction: column;
    min-height: 390px;
}

.dish-description {
    min-height: 48px;
}

.story-wide-image {
    display: block;
    width: 100%;
    height: 330px;
    object-fit: cover;
    object-position: center;
    border: 1px solid #443729;
    border-radius: 10px;
}

.dish-description {
    color: #aaa49a;
    font-size: 12px;
    line-height: 1.5;
    min-height: 37px;
    margin-top: 4px;
}

.dish-price {
    color: var(--gold-light);
    font-size: 15px;
    font-weight: 700;
    margin-top: 9px;
}

.story-image {
    width: 100%;
    height: 260px;
    object-fit: cover;
    border: 1px solid #342b20;
}

.quote-panel {
    background: #11110f;
    border: 1px solid #342b20;
    padding: 24px;
    height: 100%;
}

.quote-mark {
    color: var(--gold);
    font-family: 'Playfair Display', serif;
    font-size: 42px;
    line-height: 1;
}

.info-box {
    background: #151513;
    border: 1px solid #3b3022;
    padding: 17px;
    min-height: 132px;
    height: 100%;
}

.info-heading {
    color: var(--gold-light);
    font-size: 10px;
    letter-spacing: 1.8px;
    font-weight: 600;
    margin-bottom: 10px;
}

.info-copy {
    color: #c2baae;
    font-size: 12px;
    line-height: 1.75;
}

.footer-brand {
    color: var(--gold-light);
    font-family: 'Playfair Display', serif;
    font-size: 20px;
    letter-spacing: 2px;
}

/* Buttons */

.stButton > button {
    background: rgba(10, 10, 9, .72) !important;
    color: var(--gold-light) !important;
    border: 1px solid var(--gold) !important;
    border-radius: 3px !important;
    min-height: 43px;
    font-size: 11px !important;
    font-weight: 700 !important;
    letter-spacing: 1.2px !important;
    box-shadow: none !important;
}

.stButton > button p,
.stButton > button span {
    color: var(--gold-light) !important;
}

.stButton > button:hover {
    background: var(--gold) !important;
    color: #100d08 !important;
    border-color: var(--gold-light) !important;
}

.stButton > button:hover p,
.stButton > button:hover span {
    color: #100d08 !important;
}


/* FORCE DARK FORM CONTROLS */
.stTextInput input,
.stTextArea textarea,
.stNumberInput input,
.stDateInput input,
.stTimeInput input,
[data-baseweb="input"],
[data-baseweb="textarea"],
[data-baseweb="select"],
[data-baseweb="base-input"],
[data-testid="stDateInputField"],
[data-testid="stTimeInputField"] {
    background-color: #151513 !important;
    color: #F5F0E6 !important;
    -webkit-text-fill-color: #F5F0E6 !important;
    border-color: #A88B55 !important;
}

[data-baseweb="input"] *,
[data-baseweb="textarea"] *,
[data-baseweb="select"] *,
.stNumberInput button {
    background-color: #151513 !important;
    color: #F5F0E6 !important;
    fill: #F5F0E6 !important;
}
/* Menu filters */

.stTextInput input,
.stSelectbox div[data-baseweb="select"] > div {
    background: #151513 !important;
    color: var(--ivory) !important;
    border-color: #59462e !important;
}

.stTextArea textarea,
.stNumberInput input,
.stDateInput input,
.stTimeInput input {
    background: #151513 !important;
    color: #F5F0E6 !important;
    border: 1px solid #59462e !important;
}

.stTextInput input,
.stTextArea textarea {
    color: #F5F0E6 !important;
}

.stSelectbox div[data-baseweb="select"] > div {
    background: #151513 !important;
    color: #F5F0E6 !important;
}

.stCheckbox label {
    color: var(--ivory) !important;
}

[data-testid="stHorizontalBlock"] { gap: 1rem; }

@media (max-width: 800px) {
    .block-container {
        padding-left: 1rem;
        padding-right: 1rem;
    }

    .hero {
        min-height: 430px;
        padding: 25px;
    }

    .hero-food {
        width: 100%;
        opacity: .34;
        -webkit-mask-image: linear-gradient(90deg, transparent, black);
        mask-image: linear-gradient(90deg, transparent, black);
    }
}

/* FIX: DARK AI CHAT BOTTOM AREA */
[data-testid="stBottom"],
[data-testid="stBottom"] > div,
[data-testid="stBottomBlockContainer"] {
    background-color: #090908 !important;
}

[data-testid="stChatInput"],
[data-testid="stChatInput"] > div {
    background-color: #151513 !important;
    border: 1px solid #59462e !important;
    border-radius: 8px !important;
}

[data-testid="stChatInput"] textarea {
    background-color: #151513 !important;
    color: #f5f0e8 !important;
    -webkit-text-fill-color: #f5f0e8 !important;
}

[data-testid="stChatInput"] textarea::placeholder {
    color: #b7b0a5 !important;
}

[data-testid="stBottom"] p {
    color: #b7b0a5 !important;
}


/* DARK THEME FOR TABLES, TABS AND FORMS */

[data-testid="stDataFrame"],
[data-testid="stDataEditor"],
[data-testid="stTable"] {
    background: #151513 !important;
    color: #f5f0e8 !important;
}

[data-testid="stDataFrame"] *,
[data-testid="stDataEditor"] * {
    color: #f5f0e8 !important;
}

[data-testid="stForm"] {
    background: #151513 !important;
    border: 1px solid #403322 !important;
    padding: 20px !important;
    border-radius: 8px !important;
}

[data-testid="stTabs"] [role="tablist"] {
    background: #151513 !important;
}

[data-testid="stTabs"] button {
    color: #e0b765 !important;
}

[data-testid="stMetric"] {
    background: #151513 !important;
    border: 1px solid #403322 !important;
    padding: 15px !important;
    border-radius: 8px !important;
}

[data-testid="stMetric"] label,
[data-testid="stMetric"] [data-testid="stMetricValue"] {
    color: #f5f0e8 !important;
}

</style>
""", unsafe_allow_html=True)

# ============================================================
# NAVIGATION
# ============================================================

def navigate(page):
    st.session_state.page = page


logo, home, menu, about, reservations, ai, contact, admin = st.columns(
    [2.5, .7, .7, .7, 1.25, 1.15, .8, .7]
)

with logo:
    st.markdown("""
    <div class="brand-name">âœ¦ SAFFRON<br>COURTYARD</div>
    <div class="brand-sub">AUTHENTIC Â· FLAVOURFUL Â· MEMORABLE</div>
    """, unsafe_allow_html=True)

nav_items = [
    (home, "HOME", "Home"),
    (menu, "MENU", "Menu"),
    (about, "ABOUT", "About"),
    (reservations, "RESERVATIONS", "Reservations"),
    (ai, "AI ASSISTANT", "AI Assistant"),
    (contact, "CONTACT", "Contact"),
    (admin, "ADMIN", "Admin"),
]

for col, label, page in nav_items:
    with col:
        st.button(
            label,
            key=f"nav_{page}",
            use_container_width=True,
            on_click=navigate,
            args=(page,)
        )

st.markdown('<hr class="section-rule">', unsafe_allow_html=True)


# ============================================================
# HOMEPAGE - ORIGINAL APPROVED DESIGN
# ============================================================

if st.session_state.page == "Home":

    st.markdown("""
    <section class="hero">
        <img class="hero-food"
             src="https://images.unsplash.com/photo-1563379091339-03246963d96c?w=1200&q=90"
             alt="Pakistani biryani">
        <div class="hero-copy">
            <div class="gold-label">A MODERN PAKISTANI DINING EXPERIENCE</div>
            <h1>Taste Crafted<br>to <span class="gold">Perfection.</span></h1>
            <div class="hero-divider"></div>
            <p>
                From traditional recipes to thoughtful presentation,
                discover a celebration of rich flavours and memorable dining.
            </p>
        </div>
    </section>
    """, unsafe_allow_html=True)

    st.write("")
    cta1, cta2, spacer = st.columns([1.1, 1, 4])

    with cta1:
        if st.button("EXPLORE MENU  â†’", key="hero_menu", use_container_width=True):
            st.session_state.page = "Menu"
            st.rerun()

    with cta2:
        if st.button("OUR STORY", key="hero_story", use_container_width=True):
            st.session_state.page = "About"
            st.rerun()

    st.markdown('<hr class="section-rule">', unsafe_allow_html=True)

    st.markdown(
        '<div class="gold-label">A TASTE OF SAFFRON</div>',
        unsafe_allow_html=True
    )
    st.markdown(
        '<div class="section-title">Signature Collection</div>',
        unsafe_allow_html=True
    )
    st.markdown(
        '<div class="section-subtitle">A glimpse of the flavours waiting for you.</div>',
        unsafe_allow_html=True
    )

    dishes = [
        (
            "Chicken Biryani",
            "Fragrant basmati rice with tender chicken and aromatic spices.",
            "https://images.unsplash.com/photo-1589302168068-964664d93dc0?w=900&q=85",
        ),
        (
            "Chicken Karahi",
            "Traditional karahi with tomatoes, herbs and spices.",
            "https://images.unsplash.com/photo-1603894584373-5ac82b2ae398?w=900&q=85",
        ),
        (
            "Seekh Kebab",
            "Juicy grilled kebabs, served with fresh salad and chutney.",
            "https://images.unsplash.com/photo-1529042410759-befb1204b468?w=900&q=85",
        ),
    ]

    cols = st.columns(3)

    for index, (col, dish) in enumerate(zip(cols, dishes)):
        name, description, image_url = dish

        with col:
            st.markdown(f"""
            <div class="dish-card">
                <img src="{image_url}" alt="{name}">
                <div class="dish-body">
                    <div class="dish-name">{name}</div>
                    <div class="dish-description">{description}</div>
                </div>
            </div>
            """, unsafe_allow_html=True)

            if st.button(
                "VIEW MENU  â†’",
                key=f"signature_menu_{index}",
                use_container_width=True,
            ):
                st.session_state.page = "Menu"
                st.rerun()
    st.markdown('<hr class="section-rule">', unsafe_allow_html=True)


    story_text, story_img = st.columns(
        [0.9, 1.6],
        vertical_alignment="center"
    )

    with story_text:
        st.markdown(
            '<div class="gold-label">OUR STORY</div>',
            unsafe_allow_html=True
        )

        st.markdown(
            '<div class="section-title" style="font-size:32px;">Passion in Every Plate</div>',
            unsafe_allow_html=True
        )

        st.markdown("""
        <p style="font-size:14px;">
        At Saffron Courtyard, we celebrate the rich traditions of Pakistani
        cuisine. Every dish brings together authentic flavours, warm
        hospitality and the joy of sharing a memorable meal.
        </p>
        """, unsafe_allow_html=True)

        if st.button("DISCOVER OUR STORY  â†’", key="story_link"):
            st.session_state.page = "About"
            st.rerun()

    with story_img:
        st.markdown("""
        <img class="story-wide-image"
             src="https://images.unsplash.com/photo-1517248135467-4c7edcad34c4?w=1400&q=90"
             alt="Warm, elegant restaurant dining room">
        """, unsafe_allow_html=True)

    st.markdown('<hr class="section-rule">', unsafe_allow_html=True)

    info_cols = st.columns(4)

    info = [
        (
            "OPENING HOURS",
            "Saturday â€“ Thursday: 12 PM â€“ 11 PM<br>"
            "Friday: 2 PM â€“ 11 PM<br>"
            "Last delivery: 10:15 PM"
        ),
        (
            "DELIVERY AREAS",
            "Clifton Â· DHA Â· Saddar Â· PECHS<br>"
            "Minimum order: Rs. 800"
        ),
        (
            "DELIVERY",
            "Area-based delivery charges<br>"
            "Delivery only in listed areas"
        ),
        (
            "FIND US",
            "Block 4, Clifton<br>"
            "Karachi, Pakistan"
        ),
    ]

    for col, (heading, copy) in zip(info_cols, info):
        with col:
            st.markdown(f"""
            <div class="info-box">
                <div class="info-heading">{heading}</div>
                <div class="info-copy">{copy}</div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown('<hr class="section-rule">', unsafe_allow_html=True)

    footer_left, footer_mid, footer_right = st.columns([2, 2, 1])

    with footer_left:
        st.markdown(
            '<div class="footer-brand">âœ¦ SAFFRON COURTYARD</div>',
            unsafe_allow_html=True
        )

    with footer_mid:
        st.markdown(
            '<p style="font-size:11px;text-align:center;">Â© 2026 Saffron Courtyard. All rights reserved.</p>',
            unsafe_allow_html=True
        )

    with footer_right:
        st.markdown(
            '<p style="font-size:11px;text-align:right;">KARACHI Â· PAKISTAN</p>',
            unsafe_allow_html=True
        )


# ============================================================
# MENU PAGE - LIVE DATA FROM NEON POSTGRESQL
# ============================================================

elif st.session_state.page == "Menu":

    if st.button("ORDER FOOD", type="primary"):
        st.session_state.page = "Order"
        st.rerun()


    st.markdown(
        '<div class="gold-label">DISCOVER OUR FLAVOURS</div>',
        unsafe_allow_html=True
    )
    st.markdown(
        '<div class="section-title">Our Menu</div>',
        unsafe_allow_html=True
    )
    st.markdown(
        '<div class="section-subtitle">Explore the authentic flavours of Saffron Courtyard.</div>',
        unsafe_allow_html=True
    )

    try:
        all_items = get_menu_items()

        if not all_items:
            st.warning("No menu items found in the database.")

        else:
            categories = sorted({
                item.category for item in all_items
            })

            search_col, category_col, availability_col = st.columns(
                [2, 2, 1]
            )

            with search_col:
                search_term = st.text_input(
                    "Search dishes",
                    placeholder="Search by dish name or item code..."
                )

            with category_col:
                selected_category = st.selectbox(
                    "Category",
                    ["All Categories"] + categories
                )

            with availability_col:
                available_only = st.checkbox(
                    "Available only",
                    value=False
                )

            # Filter records without changing the database
            filtered_items = all_items

            if search_term.strip():
                term = search_term.strip().casefold()

                filtered_items = [
                    item for item in filtered_items
                    if term in item.name.casefold()
                    or term in (item.item_code or "").casefold()
                    or term in item.category.casefold()
                ]

            if selected_category != "All Categories":
                filtered_items = [
                    item for item in filtered_items
                    if item.category == selected_category
                ]

            if available_only:
                filtered_items = [
                    item for item in filtered_items
                    if item.is_available
                ]

            st.markdown(
                '<hr class="section-rule">',
                unsafe_allow_html=True
            )

            st.markdown(
                f'<div class="gold-label">{len(filtered_items)} MENU ITEMS</div>',
                unsafe_allow_html=True
            )

            if not filtered_items:
                st.info("No matching dishes found. Try another search.")

            else:
                for start in range(0, len(filtered_items), 3):
                    columns = st.columns(3)

                    for column, item in zip(
                        columns,
                        filtered_items[start:start + 3]
                    ):
                        with column:
                            name = html.escape(item.name)
                            category = html.escape(item.category)
                            code = html.escape(item.item_code or "N/A")
                            allergens = html.escape(
                                item.allergens or "Not specified"
                            )
                            description = html.escape(
                                item.description or "Description not provided."
                            )

                            if item.is_available:
                                status = (
                                    '<div style="color:#9cc69a;'
                                    'font-size:10px;margin-top:10px;">'
                                    'â— AVAILABLE</div>'
                                )
                            else:
                                status = (
                                    '<div style="color:#d58b79;'
                                    'font-size:10px;margin-top:10px;">'
                                    'â— CURRENTLY UNAVAILABLE</div>'
                                )

                            # st.html renders HTML as HTML, not code.
                            st.html(f"""
                            <div class="dish-card" style="margin-bottom:18px;">
                                <div class="dish-body">
                                    <div class="gold-label">{category}</div>

                                    <div class="dish-name"
                                         style="margin-top:8px;">
                                        {name}
                                    </div>

                                    <div class="dish-description">
                                        {description}
                                    </div>

                                    <div class="dish-price">
                                        Rs. {item.price:,.2f}
                                    </div>

                                    <div style="color:#aaa49a;
                                                font-size:11px;
                                                line-height:1.7;
                                                margin-top:10px;">
                                        Item code: {code}<br>
                                        Listed allergens: {allergens}
                                    </div>

                                    {status}
                                </div>
                            </div>
                            """)

            st.markdown('<hr class="section-rule">', unsafe_allow_html=True)

            st.markdown("""
            <div class="info-box">
                <div class="info-heading">ALLERGY INFORMATION</div>
                <div class="info-copy">
                    Listed allergens are provided for reference.
                    The restaurant cannot guarantee any dish is allergen-free.
                    Customers with allergies should consult the restaurant manager.
                </div>
            </div>
            """, unsafe_allow_html=True)

    except Exception as error:
        st.error("Unable to load the menu from PostgreSQL.")
        st.exception(error)


# ============================================================
# ABOUT PAGE
# ============================================================

elif st.session_state.page == "About":

    st.markdown(
        '<div class="gold-label">OUR STORY</div>',
        unsafe_allow_html=True
    )
    st.markdown(
        '<div class="section-title">Passion in Every Plate</div>',
        unsafe_allow_html=True
    )

    st.markdown("""
    <img class="story-image"
         src="https://images.unsplash.com/photo-1517248135467-4c7edcad34c4?w=1400&q=90"
         alt="Chef preparing food">
    """, unsafe_allow_html=True)

    st.markdown("""
    At Saffron Courtyard, we celebrate the traditions of Pakistani cuisine.

    Our restaurant brings together rich flavours, warm hospitality
    and the joy of sharing a memorable meal.
    """)


# ============================================================
# OTHER PAGES - TO BE BUILT NEXT
# ============================================================

elif st.session_state.page == "Order":
    st.markdown('<div class="gold-label">FRESH FROM OUR KITCHEN</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-title">Place Your Order</div>', unsafe_allow_html=True)
    st.write("Choose your favourite dishes and review your order.")

    menu_items = get_menu_items()
    available_items = [item for item in menu_items if item.is_available]

    if not available_items:
        st.warning("The menu is currently unavailable.")
    else:
        quantities = {}

        st.subheader("1. Select Your Dishes")
        for item in available_items:
            col1, col2 = st.columns([3, 1])
            with col1:
                st.write(f"**{item.name}**")
                st.caption(f"Rs. {item.price} | {item.category}")
            with col2:
                quantities[item.item_code] = st.number_input(
                    "Quantity",
                    min_value=0,
                    max_value=20,
                    value=0,
                    key=f"order_qty_{item.item_code}"
                )

        selected_items = [
            {"item_code": code, "quantity": int(qty)}
            for code, qty in quantities.items() if qty > 0
        ]

        item_lookup = {item.item_code: item for item in available_items}
        total = sum(
            float(item_lookup[x["item_code"]].price) * x["quantity"]
            for x in selected_items
        )

        st.divider()
        st.subheader("2. Your Order Summary")

        if selected_items:
            for entry in selected_items:
                item = item_lookup[entry["item_code"]]
                line_total = float(item.price) * entry["quantity"]
                st.write(f"{item.name} ? {entry['quantity']} ? Rs. {line_total:,.2f}")
        else:
            st.caption("Your cart is empty. Select dishes above.")

        st.markdown(f"### Total: Rs. {total:,.2f}")
        st.caption("Delivery charges, if applicable, are not included.")

        st.divider()
        st.subheader("3. Checkout")

        customer_name = st.text_input("Full Name")
        phone = st.text_input("Phone Number")
        order_type = st.radio(
            "Order Type",
            ["pickup", "dine_in", "delivery"],
            format_func=lambda x: {
                "pickup": "Pickup",
                "dine_in": "Dine In",
                "delivery": "Delivery"
            }[x],
            horizontal=True
        )

        delivery_address = ""
        if order_type == "delivery":
            delivery_address = st.text_area("Delivery Address")

        notes = st.text_area("Special Requests (Optional)")
        customer_confirmed = st.checkbox(
            "I confirm that my order and details are correct."
        )

        if st.button("PLACE ORDER", type="primary", use_container_width=True):
            if not customer_name.strip() or not phone.strip():
                st.error("Please enter your name and phone number.")
            elif not selected_items:
                st.error("Please select at least one dish.")
            elif order_type == "delivery" and not delivery_address.strip():
                st.error("Please enter your delivery address.")
            elif not customer_confirmed:
                st.warning("Please confirm your order.")
            else:
                async def save_order():
                    db = create_database_manager()
                    try:
                        return await _create_order(
                            db,
                            customer_name.strip(),
                            phone.strip(),
                            order_type,
                            selected_items,
                            delivery_address.strip(),
                            notes.strip(),
                            True,
                        )
                    finally:
                        await db.close()

                try:
                    result = asyncio.run(save_order())
                    if "ORDER SUCCESSFULLY PLACED" in result:
                        st.success(result)
                    else:
                        st.error(result)
                except Exception as e:
                    st.error(f"Order failed: {e}")

    if st.button("BACK TO MENU"):
        st.session_state.page = "Menu"
        st.rerun()

elif st.session_state.page == "Reservations":
    st.markdown('<div class="gold-label">PLAN YOUR VISIT</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-title">Table Reservations</div>', unsafe_allow_html=True)

    st.write("Reserve your table at Saffron Courtyard.")

    with st.form("reservation_form"):
        customer_name = st.text_input("Full Name")
        phone = st.text_input("Phone Number")
        email = st.text_input("Email Address")

        reservation_date = st.date_input("Reservation Date")
        reservation_time = st.time_input("Reservation Time")

        guest_count = st.number_input(
            "Number of Guests",
            min_value=1,
            max_value=10,
            value=2
        )

        special_requests = st.text_area("Special Requests (Optional)")

        customer_confirmed = st.checkbox(
            "I confirm that these reservation details are correct."
        )

        submitted = st.form_submit_button("Confirm Reservation")

    if submitted:
        if not customer_name.strip() or not phone.strip() or not email.strip():
            st.error("Please fill in your name, phone number and email.")
        elif not customer_confirmed:
            st.warning("Please confirm your reservation details.")
        else:
            async def save_booking():
                db = create_database_manager()
                try:
                    return await _create_reservation(
                        db,
                        customer_name.strip(),
                        phone.strip(),
                        email.strip(),
                        reservation_date.strftime("%Y-%m-%d"),
                        reservation_time.strftime("%H:%M"),
                        int(guest_count),
                        special_requests.strip(),
                        True,
                    )
                finally:
                    await db.close()

            try:
                result = asyncio.run(save_booking())
                st.success(result)
            except Exception as e:
                st.error(f"Reservation failed: {e}")
    st.markdown("""
    **Reservation information**

    - Reservations can be made up to 30 days ahead.
    - Each reservation holds a table for 90 minutes.
    - Tables cannot be joined.
    - Parties above 10 guests should contact the restaurant manager.
    - Last reservation start time: 9:30 PM.
    """)


# ============================================================
# AI ASSISTANT PAGE
# ============================================================

elif st.session_state.page == "AI Assistant":

    st.markdown(
        '<div class="gold-label">YOUR RESTAURANT COMPANION</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-title">Saffron AI Assistant</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-subtitle">'
        'Ask us anything about our food, delivery and restaurant.'
        '</div>',
        unsafe_allow_html=True
    )

    # Initialize conversation history
    if "chat_messages" not in st.session_state:
        st.session_state.chat_messages = []

    if "agent_history" not in st.session_state:
        st.session_state.agent_history = []

    # Clear conversation
    col1, col2 = st.columns([4, 1])

    with col2:
        if st.button("CLEAR CHAT"):
            st.session_state.chat_messages = []
            st.session_state.agent_history = []
            st.rerun()

    # Welcome message
    if not st.session_state.chat_messages:
        with st.chat_message("assistant"):
            st.write(
                "Assalam-o-Alaikum! Welcome to Saffron Courtyard. "
                "I'm your restaurant assistant. "
                "Ask me about our menu, prices, delivery areas "
                "or restaurant policies!"
            )

    # Display previous messages
    for message in st.session_state.chat_messages:
        with st.chat_message(message["role"]):
            st.write(message["content"])

    # Chat input
    user_input = st.chat_input(
        "Ask about our menu, prices or delivery..."
    )

    if user_input:

        st.session_state.chat_messages.append({
            "role": "user",
            "content": user_input
        })

        with st.chat_message("user"):
            st.write(user_input)

        with st.chat_message("assistant"):

            with st.spinner("Saffron Assistant is thinking..."):

                try:
                    answer, updated_history = ask_ai(
                        user_input,
                        st.session_state.agent_history
                    )

                    st.write(answer)

                    st.session_state.agent_history = updated_history

                    st.session_state.chat_messages.append({
                        "role": "assistant",
                        "content": answer
                    })

                except Exception as error:

                    st.error(
                        f"Assistant error: {type(error).__name__}: {error}"
                    )




elif st.session_state.page == "Admin":

    st.markdown('<div class="gold-label">RESTAURANT MANAGEMENT</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-title">Admin Dashboard</div>', unsafe_allow_html=True)
    st.write("Live overview of restaurant orders, reservations and customer feedback.")

    async def load_admin_data():
        db = create_database_manager()
        try:
            async with db.session() as session:
                orders_result = await session.execute(
                    select(Order)
                    .options(selectinload(Order.customer), selectinload(Order.items))
                    .order_by(Order.created_at.desc())
                )
                reservations_result = await session.execute(
                    select(Reservation)
                    .options(selectinload(Reservation.customer))
                    .order_by(Reservation.reservation_at.desc())
                )
                complaints_result = await session.execute(
                    select(Complaint)
                    .options(selectinload(Complaint.customer))
                    .order_by(Complaint.created_at.desc())
                )

                return (
                    orders_result.scalars().all(),
                    reservations_result.scalars().all(),
                    complaints_result.scalars().all()
                )
        finally:
            await db.close()

    try:
        orders, reservations, complaints = asyncio.run(load_admin_data())

        c1, c2, c3 = st.columns(3)
        c1.metric("Total Orders", len(orders))
        c2.metric("Reservations", len(reservations))
        c3.metric("Complaints", len(complaints))

        st.markdown("---")

        order_tab, reservation_tab, complaint_tab = st.tabs(
            ["ORDERS", "RESERVATIONS", "COMPLAINTS"]
        )

        with order_tab:
            st.subheader("Customer Orders")
            if orders:
                order_data = []
                for order in orders:
                    order_data.append({
                        "Order ID": str(order.id)[:8],
                        "Customer": order.customer.full_name,
                        "Phone": order.customer.phone,
                        "Type": order.order_type,
                        "Items": ", ".join(
                            f"{item.item_name} x{item.quantity}"
                            for item in order.items
                        ),
                        "Total (Rs.)": float(order.total_amount),
                        "Status": order.status,
                        "Date": str(order.created_at)
                    })
                st.dataframe(order_data, use_container_width=True, hide_index=True)
            else:
                st.info("No orders have been placed yet.")

        with reservation_tab:
            st.subheader("Table Reservations")
            if reservations:
                reservation_data = []
                for booking in reservations:
                    reservation_data.append({
                        "Customer": booking.customer.full_name,
                        "Phone": booking.customer.phone,
                        "Date & Time": str(booking.reservation_at),
                        "Guests": booking.guest_count,
                        "Table": booking.table_no or "Not assigned",
                        "Status": booking.status,
                        "Requests": booking.special_requests or ""
                    })
                st.dataframe(reservation_data, use_container_width=True, hide_index=True)
            else:
                st.info("No reservations have been made yet.")

        with complaint_tab:
            st.subheader("Customer Feedback & Complaints")
            if complaints:
                complaint_data = []
                for complaint in complaints:
                    complaint_data.append({
                        "Reference": str(complaint.id)[:8],
                        "Customer": complaint.customer.full_name if complaint.customer else "Unknown",
                        "Subject": complaint.subject,
                        "Description": complaint.description,
                        "Status": complaint.status,
                        "Date": str(complaint.created_at)
                    })
                st.dataframe(complaint_data, use_container_width=True, hide_index=True)
            else:
                st.info("No customer complaints yet.")

        if st.button("REFRESH DASHBOARD"):
            st.rerun()

    except Exception as e:
        st.error(f"Unable to load dashboard data: {e}")

elif st.session_state.page == "Contact":
    st.markdown('<div class="gold-label">WE VALUE YOUR EXPERIENCE</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-title">Feedback & Complaints</div>', unsafe_allow_html=True)
    st.write("Tell us about your experience. Our team values your feedback.")

    with st.form("complaint_form"):
        customer_name = st.text_input("Full Name")
        phone = st.text_input("Phone Number")
        order_id = st.text_input("Order ID")
        subject = st.selectbox(
            "Feedback Type",
            ["Food Quality", "Service", "Order Issue", "Reservation Issue", "Other Feedback"]
        )
        description = st.text_area("Describe Your Experience")
        submitted = st.form_submit_button("SUBMIT FEEDBACK")

    if submitted:
        if not all([customer_name.strip(), phone.strip(), order_id.strip(), description.strip()]):
            st.error("Please complete all required fields.")
        else:
            async def save_complaint():
                from uuid import UUID

                db = create_database_manager()
                try:
                    async with db.session() as session:
                        try:
                            parsed_order_id = UUID(order_id.strip())
                        except ValueError:
                            return None

                        result = await session.execute(
                            select(Order)
                            .join(Customer, Order.customer_id == Customer.id)
                            .where(
                                Order.id == parsed_order_id,
                                Customer.phone == phone.strip()
                            )
                        )
                        order = result.scalar_one_or_none()

                        if order is None:
                            return None

                        complaint = Complaint(
                            customer_id=order.customer_id,
                            order_id=order.id,
                            subject=subject,
                            description=description.strip(),
                            status="open"
                        )
                        session.add(complaint)
                        await session.commit()
                        return complaint.id
                finally:
                    await db.close()

            try:
                complaint_id = asyncio.run(save_complaint())

                if complaint_id is None:
                    st.error("Invalid Order ID or phone number. Please check your details.")
                else:
                    st.success("Your complaint has been submitted successfully.")
                    st.write(f"Reference ID: {complaint_id}")

            except Exception as e:
                st.error(f"Submission failed: {e}")
    st.markdown(
        '<div class="section-title">Contact Saffron Courtyard</div>',
        unsafe_allow_html=True
    )

    st.markdown("""
    **Address**

    Block 4, Clifton, Karachi, Pakistan.

    **Opening hours**

    Saturday â€“ Thursday: 12:00 PM â€“ 11:00 PM

    Friday: 2:00 PM â€“ 11:00 PM

    **Delivery areas**

    Clifton, DHA, Saddar and PECHS.
    """)

    st.markdown("""
    **Delivery charges**

    - Clifton: Rs. 100
    - DHA: Rs. 150
    - Saddar: Rs. 200
    - PECHS: Rs. 250

    Minimum order: Rs. 800 before delivery fee.
    """)


# ============================================================
# BACK TO HOME
# ============================================================

if st.session_state.page != "Home":
    st.markdown('<hr class="section-rule">', unsafe_allow_html=True)

    if st.button("â† BACK TO HOME", key="back_home"):
        st.session_state.page = "Home"
        st.rerun()




