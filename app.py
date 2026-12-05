import hashlib
from datetime import datetime
import streamlit as st

# ==========================================
# 1. CAU HINH TRANG & BAO MAT (SECURITY)
# ==========================================
st.set_page_config(
    page_title="POS Tra Sua - He Thong Tinh Bill",
    page_icon="🧋",
    layout="wide",
)


def hash_password(password: str) -> str:
    """Ma hoa mat khau bang SHA-256 de khong luu plain-text."""
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


# Danh sach tai khoan mau (Co the thay doi mat khau tai day)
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

# Khoi tao Session State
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
if "selected_drink" not in st.session_state:
    st.session_state.selected_drink = None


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
            st.error("Tai khoan tam khoa do nhap sai qua 5 lan. Vui long tai lai trang (F5) de thu lai.")
            return

        with st.form("login_form"):
            username = st.text_input("Ten dang nhap", placeholder="Nhap 'admin' hoac 'staff'")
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
                    st.error(f"Sai ten dang nhap hoac mat khau! Con lai {remaining} lan thu.")

        with st.expander("Tai khoan demo danh cho kiem thu"):
            st.markdown(
                "- **Quan ly (Full quyen):** `admin` / `admin123`\n"
                "- **Thu ngan (Ban hang):** `staff` / `123456`"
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
# 4. DIALOG TUY CHINH MON & THEM TOPPING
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
        sugar = st.selectbox("Muc duong:", ["100% Duong", "70% Duong", "50% Duong", "30% Duong", "0% (Khong duong)"])
    with c2:
        ice = st.selectbox("Muc da:", ["100% Da", "70% Da", "50% Da", "30% Da", "Khong da / Da rieng"])

    st.markdown("**Chon them Topping:**")
    selected_toppings = []
    t_cols = st.columns(2)
    for idx, (t_name, t_price) in enumerate(TOPPINGS.items()):
        with t_cols[idx % 2]:
            if st.checkbox(f"{t_name} (+{t_price // 1000}k)", key=f"top_{drink['id']}_{idx}"):
                selected_toppings.append((t_name, t_price))

    qty = st.number_input("So luong ly:", min_value=1, max_value=50, value=1)
    note = st.text_input("Ghi chu pha che:", placeholder="Vi du: It ngot, khong lay ong hut...")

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
# 5. SIDEBAR THONG TIN CA & BAO MAT
# ==========================================
with st.sidebar:
    user = st.session_state.user_info
    st.markdown(f"### 👤 {user['name']}")
    role_label = "Quan ly (Admin)" if user["role"] == "admin" else "Thu ngan (Staff)"
    st.caption(f"Vai tro: **{role_label}**")
    st.caption(f"Thoi gian mo ca: {datetime.now().strftime('%H:%M - %d/%m/%Y')}")

    st.divider()
    if user["role"] == "admin":
        page = st.radio("Dieu huong:", ["🧋 Quay Tinh Bill", "📊 Bao cao Doanh thu (Admin)"])
    else:
        page = "🧋 Quay Tinh Bill"
        st.info("Che do Thu ngan: Chi Quan ly moi xem duoc bao cao doanh thu tong.")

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
            search_kw = st.text_input("Tim mon nhanh:", placeholder="Nhap ten tra sua, tra trai cay...")
        with filter_col2:
            categories = ["Tat ca"] + sorted(list({m["category"] for m in MENU_ITEMS}))
            selected_cat = st.selectbox("Danh muc:", categories)

        filtered_menu = [
            m
            for m in MENU_ITEMS
            if (selected_cat == "Tat ca" or m["category"] == selected_cat)
            and (search_kw.lower() in m["name"].lower())
        ]

        grid_cols = st.columns(3)
        for idx, item in enumerate(filtered_menu):
            with grid_cols[idx % 3]:
                with st.container(border=True):
                    st.image(item["image"], use_container_width=True)
                    st.markdown(f"**{item['name']}**")
                    st.caption(f"{item['category']} | **{format_vnd(item['price'])}**")
                    if st.button("➕ Chon mon", key=f"btn_{item['id']}", use_container_width=True):
                        customize_drink_modal(item)

    # --- COT PHAI: HOA DON & TIEN ICH THANH TOAN ---
    with bill_col:
        with st.container(border=True):
            st.subheader("🧾 Chi tiet Hoa don")

            order_type = st.segmented_control(
                "Hinh thuc phuc vu:",
                ["Tai quan", "Mang ve", "App Giao hang"],
                default="Tai quan",
            )
            table_or_customer = ""
            if order_type == "Tai quan":
                table_or_customer = st.text_input("So ban / The rung:", value="Ban 01")
            elif order_type == "App Giao hang":
                table_or_customer = st.text_input("Ma don ShopeeFood / Grab:", placeholder="VD: #GF-8821")
            else:
                table_or_customer = st.text_input("Ten khach mang ve:", placeholder="Khach le")

            st.divider()

            if not st.session_state.cart:
                st.info("Chua co mon nao trong bill. Hay chon mon ben trai!")
            else:
                for i, item in enumerate(st.session_state.cart):
                    c_info, c_del = st.columns([4, 1])
                    with c_info:
                        top_str = ", ".join(item["toppings"]) if item["toppings"] else "Khong topping"
                        st.markdown(
                            f"**{item['qty']}x {item['name']}** ({item['size']}) - **{format_vnd(item['total_price'])}**"
                        )
                        st.caption(f"{item['sugar']}, {item['ice']} | Topping: {top_str}")
                        if item["note"]:
                            st.caption(f"Ghi chu: _{item['note']}_")
                    with c_del:
                        if st.button("🗑️", key=f"del_{i}", help="Xoa mon nay"):
                            st.session_state.cart.pop(i)
                            st.rerun()

                if st.button("Xoa toan bo gio hang", type="secondary"):
                    st.session_state.cart = []
                    st.rerun()

                st.divider()

                # Tinh tien & Giam gia
                subtotal = sum(x["total_price"] for x in st.session_state.cart)
                promo_input = st.text_input("Ma khuyen mai (TRASUA10 / KHACHQUEN):").strip().upper()

                discount = 0
                if promo_input in PROMO_CODES:
                    promo = PROMO_CODES[promo_input]
                    if promo["type"] == "percent":
                        discount = int(subtotal * promo["value"] / 100)
                    else:
                        discount = promo["value"]
                    st.success(f"Ap dung ma **{promo_input}**: {promo['desc']}")
                elif promo_input:
                    st.warning("Ma khuyen mai khong hop le.")

                # Phan quyen: Chi Quan ly moi duoc giam gia thu cong
                if st.session_state.user_info["role"] == "admin":
                    manual_disc = st.number_input(
                        "Giam gia dac biet (Chi Admin):",
                        min_value=0,
                        max_value=subtotal,
                        step=5000,
                        value=0,
                    )
                    discount += manual_disc

                final_total = max(0, subtotal - discount)

                st.markdown(f"**Tam tinh:** {format_vnd(subtotal)}")
                st.markdown(f"**Giam gia:** -{format_vnd(discount)}")
                st.markdown(f"### Tong thanh toan: :green[{format_vnd(final_total)}]")

                # Tien ich thanh toan (Tien mat / Chuyen khoan VietQR)
                pay_method = st.radio(
                    "Phuong thuc thanh toan:",
                    ["Tien mat", "Chuyen khoan VietQR", "Vi MoMo / The"],
                    horizontal=True,
                )

                cash_given = final_total
                change_due = 0

                if pay_method == "Tien mat":
                    cash_given = st.number_input(
                        "Tien khach dua (VND):",
                        min_value=0,
                        value=final_total,
                        step=10000,
                    )
                    change_due = cash_given - final_total
                    if change_due >= 0:
                        st.info(f"💰 **Tien thoi lai khach:** {format_vnd(change_due)}")
                    else:
                        st.error(f"Khach dua thieu {format_vnd(abs(change_due))}")

                elif pay_method == "Chuyen khoan VietQR":
                    # Tao ma QR dong theo dung so tien bill (Vi du ngan hang MB Bank)
                    qr_url = (
                        f"https://img.vietqr.io/image/MB-0901234567-compact2.png"
                        f"?amount={final_total}&addInfo=Thanh%20toan%20Tra%20Sua"
                    )
                    st.image(qr_url, caption="Quet ma VietQR de thanh toan dung so tien", width=230)

                # Tao noi dung hoa don de in / tai ve
                order_id = f"HD{datetime.now().strftime('%H%M%S')}"
                receipt_lines = [
                    "========================================",
                    "           QUAN TRA SUA GEMINI          ",
                    "   Dia chi: Quan Binh Thanh, TP.HCM     ",
                    "========================================",
                    f"Ma HD: {order_id}",
                    f"Thoi gian: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}",
