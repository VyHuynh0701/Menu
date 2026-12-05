import hashlib
from datetime import datetime
import streamlit as st

# ==========================================
# 1. CAU HINH TRANG & BAO MAT (SECURITY)
# ==========================================
st.set_page_config(
    page_title="POS Tra Sua - Tinh Bill",
    page_icon="🧋",
    layout="wide",
)


def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


USERS_DB = {
    "admin": {
        "name": "Quan ly Cua hang",
        "role": "admin",
        "password_hash": hash_password("admin123"),
    },
    "staff": {
        "name": "Nhan vien Thu ngan",
        "role": "staff",
        "password_hash": hash_password("123456"),
    },
}

if "authenticated" not in st.session_state:
    st.session_state.authenticated = False
if "user_info" not in st.session_state:
    st.session_state.user_info = None
if "login_attempts" not in st.session_state:
    st.session_state.login_attempts = 0
if "cart" not in st.session_state:
    st.session_state.cart = []
if "order_history" not in st.session_state:
    st.session_state.order_history = []


def format_vnd(amount: int) -> str:
    return f"{amount:,.0f} d".replace(",", ".")


# ==========================================
# 2. MAN HINH DANG NHAP (SECURITY GATE)
# ==========================================
def render_login():
    col1, col2, col3 = st.columns([1, 1.2, 1])
    with col2:
        st.markdown("## 🔐 Dang nhap He thong POS")
        st.caption("Vui long dang nhap de mo khoa quay thu ngan.")

        if st.session_state.login_attempts >= 5:
            st.error("Tai khoan tam khoa do nhap sai qua 5 lan. Tai lai trang (F5) de thu lai.")
            return

        with st.form("login_form"):
            username = st.text_input("Ten dang nhap", placeholder="admin hoac staff")
            password = st.text_input("Mat khau", type="password", placeholder="Nhap mat khau")
            submitted = st.form_submit_button("Dang nhap", use_container_width=True, type="primary")

            if submitted:
                user = USERS_DB.get(username.strip().lower())
                if user and user["password_hash"] == hash_password(password):
                    st.session_state.authenticated = True
                    st.session_state.user_info = {
                        "username": username.strip().lower(),
                        "name": user["name"],
                        "role": user["role"],
                    }
                    st.session_state.login_attempts = 0
                    st.rerun()
                else:
                    st.session_state.login_attempts += 1
                    remaining = 5 - st.session_state.login_attempts
                    st.error(f"Sai thong tin dang nhap! Con lai {remaining} lan thu.")

        with st.expander("Tai khoan mac dinh"):
            st.markdown(
                "- **Quan ly (Admin):** `admin` / `admin123`\n"
                "- **Thu ngan (Staff):** `staff` / `123456`"
            )


if not st.session_state.authenticated:
    render_login()
    st.stop()


# ==========================================
# 3. DU LIEU THUC DON, TOPPING & KHUYEN MAI
# ==========================================
MENU_ITEMS = [
    {
        "id": "TS01",
        "name": "Tra Sua Tran Chau Duong Den",
        "category": "Tra Sua",
        "price": 35000,
        "image": "https://images.unsplash.com/photo-1558857563-b371033873b8?auto=format&fit=crop&w=500&q=80",
    },
    {
        "id": "TS02",
        "name": "Tra Sua O Long Nuong",
        "category": "Tra Sua",
        "price": 38000,
        "image": "https://images.unsplash.com/photo-1576092768241-dec231879fc3?auto=format&fit=crop&w=500&q=80",
    },
    {
        "id": "TS03",
        "name": "Matcha Latte Kem Cheese",
        "category": "Tra Sua",
        "price": 45000,
        "image": "https://images.unsplash.com/photo-1515823064-d6e0c04616a7?auto=format&fit=crop&w=500&q=80",
    },
    {
        "id": "TT01",
        "name": "Tra Dao Cam Sa",
        "category": "Tra Trai Cay",
        "price": 39000,
        "image": "https://images.unsplash.com/photo-1556679343-c7306c1976bc?auto=format&fit=crop&w=500&q=80",
    },
    {
        "id": "TT02",
        "name": "Tra Vai Hoa Hong",
        "category": "Tra Trai Cay",
        "price": 42000,
        "image": "https://images.unsplash.com/photo-1499638673689-79a0b5115d87?auto=format&fit=crop&w=500&q=80",
    },
    {
        "id": "DX01",
        "name": "Socola Da Xay Kem Tuoi",
        "category": "Da Xay",
        "price": 48000,
        "image": "https://images.unsplash.com/photo-1572490122747-3968b75cc699?auto=format&fit=crop&w=500&q=80",
    },
]

TOPPINGS = {
    "Tran chau den": 5000,
    "Tran chau trang 3Q": 6000,
    "Kem cheese Macchiato": 10000,
    "Thach dua / Trai cay": 5000,
    "Pudding trung": 7000,
    "Khuc bach": 8000,
}

SIZE_PRICES = {
    "Size M": 0,
    "Size L (+6k)": 6000,
}

PROMO_CODES = {
    "TRASUA10": {"type": "percent", "value": 10, "desc": "Giam 10% tong bill"},
    "KHACHQUEN": {"type": "fixed", "value": 15000, "desc": "Giam thang 15.000 d"},
}


# ==========================================
# 4. HOP THOAI TUY CHINH MON & TOPPING
# ==========================================
@st.dialog("Tuy chinh do uong")
def customize_drink_modal(drink: dict):
    col_img, col_info = st.columns([1, 1.4])
    with col_img:
        st.image(drink["image"], use_container_width=True)
    with col_info:
        st.markdown(f"### {drink['name']}")
        st.markdown(f"**Gia goc:** {format_vnd(drink['price'])}")

    size = st.radio("Chon Size:", list(SIZE_PRICES.keys()), horizontal=True)

    c1, c2 = st.columns(2)
    with c1:
        sugar = st.selectbox(
            "Muc duong:",
            ["100% Duong", "70% Duong", "50% Duong", "30% Duong", "0% Duong"],
        )
    with c2:
        ice = st.selectbox(
            "Muc da:",
            ["100% Da", "70% Da", "50% Da", "30% Da", "Khong da / Da rieng"],
        )

    st.markdown("**Chon them Topping:**")
    selected_toppings = []
    t_cols = st.columns(2)
    for idx, (t_name, t_price) in enumerate(TOPPINGS.items()):
        with t_cols[idx % 2]:
            if st.checkbox(f"{t_name} (+{t_price // 1000}k)", key=f"top_{drink['id']}_{idx}"):
                selected_toppings.append((t_name, t_price))

    qty = st.number_input("So luong ly:", min_value=1, max_value=50, value=1)
    note = st.text_input("Ghi chu pha che:", placeholder="Vi du: It ngot, khong ong hut...")

    topping_total = sum(p for _, p in selected_toppings)
    unit_price = drink["price"] + SIZE_PRICES[size] + topping_total
    line_total = unit_price * qty

    st.info(f"**Tam tinh mon nay:** {format_vnd(line_total)}")

    if st.button("Them vao hoa don", type="primary", use_container_width=True):
        st.session_state.cart.append(
            {
                "name": drink["name"],
                "size": size,
                "sugar": sugar,
                "ice": ice,
                "toppings": [t[0] for t in selected_toppings],
                "note": note.strip(),
                "qty": qty,
                "unit_price": unit_price,
                "total_price": line_total,
            }
        )
        st.rerun()


# ==========================================
# 5. SIDEBAR QUAN LY CA & BAO MAT
# ==========================================
with st.sidebar:
    user = st.session_state.user_info
    st.markdown(f"### 👤 {user['name']}")
    role_label = "Quan ly (Admin)" if user["role"] == "admin" else "Thu ngan (Staff)"
    st.caption(f"Vai tro: **{role_label}**")
    st.caption(f"Mo ca luc: {datetime.now().strftime('%H:%M - %d/%m/%Y')}")

    st.divider()
    if user["role"] == "admin":
        page = st.radio("Chuc nang:", ["🧋 Quay Tinh Bill", "📊 Bao cao Doanh thu (Admin)"])
    else:
        page = "🧋 Quay Tinh Bill"
        st.info("Che do Thu ngan: Chi Quan ly moi xem duoc bao cao doanh thu.")

    st.divider()
    if st.button("🔒 Khoa man hinh / Dang xuat", use_container_width=True):
        st.session_state.authenticated = False
        st.session_state.user_info = None
        st.rerun()


# ==========================================
# 6. TRANG QUAY TINH BILL (POS)
# ==========================================
if page == "🧋 Quay Tinh Bill":
    st.title("🧋 He Thong Tinh Bill Tra Sua")

    menu_col, bill_col = st.columns([1.45, 1], gap="large")

    # --- COT TRAI: THUC DON CO HINH ANH ---
    with menu_col:
        filter_col1, filter_col2 = st.columns([1.5, 1])
        with filter_col1:
            search_kw = st.text_input("
