
import asyncio
import html

import streamlit as st
from sqlalchemy import select, or_

from src.database import create_database_manager
from src.models import MenuItem

from src.agent import create_agent
from src.dependencies import create_dependencies
from src.settings import get_settings


# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="Saffron Courtyard | Karachi",
    page_icon="✦",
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

/* Menu filters */

.stTextInput input,
.stSelectbox div[data-baseweb="select"] > div {
    background: #151513 !important;
    color: var(--ivory) !important;
    border-color: #59462e !important;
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
</style>
""", unsafe_allow_html=True)

# ============================================================
# NAVIGATION
# ============================================================

def navigate(page):
    st.session_state.page = page


logo, home, menu, about, reservations, ai, contact = st.columns(
    [2.5, .7, .7, .7, 1.25, 1.15, .8]
)

with logo:
    st.markdown("""
    <div class="brand-name">✦ SAFFRON<br>COURTYARD</div>
    <div class="brand-sub">AUTHENTIC · FLAVOURFUL · MEMORABLE</div>
    """, unsafe_allow_html=True)

nav_items = [
    (home, "HOME", "Home"),
    (menu, "MENU", "Menu"),
    (about, "ABOUT", "About"),
    (reservations, "RESERVATIONS", "Reservations"),
    (ai, "AI ASSISTANT", "AI Assistant"),
    (contact, "CONTACT", "Contact"),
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
        if st.button("EXPLORE MENU  →", key="hero_menu", use_container_width=True):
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
                "VIEW MENU  →",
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

        if st.button("DISCOVER OUR STORY  →", key="story_link"):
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
            "Saturday – Thursday: 12 PM – 11 PM<br>"
            "Friday: 2 PM – 11 PM<br>"
            "Last delivery: 10:15 PM"
        ),
        (
            "DELIVERY AREAS",
            "Clifton · DHA · Saddar · PECHS<br>"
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
            '<div class="footer-brand">✦ SAFFRON COURTYARD</div>',
            unsafe_allow_html=True
        )

    with footer_mid:
        st.markdown(
            '<p style="font-size:11px;text-align:center;">© 2026 Saffron Courtyard. All rights reserved.</p>',
            unsafe_allow_html=True
        )

    with footer_right:
        st.markdown(
            '<p style="font-size:11px;text-align:right;">KARACHI · PAKISTAN</p>',
            unsafe_allow_html=True
        )


# ============================================================
# MENU PAGE - LIVE DATA FROM NEON POSTGRESQL
# ============================================================

elif st.session_state.page == "Menu":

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
                                    '● AVAILABLE</div>'
                                )
                            else:
                                status = (
                                    '<div style="color:#d58b79;'
                                    'font-size:10px;margin-top:10px;">'
                                    '● CURRENTLY UNAVAILABLE</div>'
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

elif st.session_state.page == "Reservations":

    st.markdown(
        '<div class="gold-label">PLAN YOUR VISIT</div>',
        unsafe_allow_html=True
    )
    st.markdown(
        '<div class="section-title">Table Reservations</div>',
        unsafe_allow_html=True
    )

    st.info("Online reservations will be connected to PostgreSQL in the next stage.")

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


elif st.session_state.page == "Contact":

    st.markdown(
        '<div class="gold-label">GET IN TOUCH</div>',
        unsafe_allow_html=True
    )
    st.markdown(
        '<div class="section-title">Contact Saffron Courtyard</div>',
        unsafe_allow_html=True
    )

    st.markdown("""
    **Address**

    Block 4, Clifton, Karachi, Pakistan.

    **Opening hours**

    Saturday – Thursday: 12:00 PM – 11:00 PM

    Friday: 2:00 PM – 11:00 PM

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

    if st.button("← BACK TO HOME", key="back_home"):
        st.session_state.page = "Home"
        st.rerun()
