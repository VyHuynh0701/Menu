import hashlib
from datetime import datetime
import streamlit as st

st.set_page_config(page_title="POS Tra Sua", page_icon="🧋", layout="wide")


def hash_pw(pw: str) -> str:
    return hashlib.sha256(pw.encode("utf-8")).hexdigest()


USERS = {
    "admin": {"name": "Quan ly", "role": "admin", "pw": hash_pw("admin123")},
    "staff": {"name": "Thu ngan", "role": "staff", "pw": hash_pw("123456")},
}

for k, v in {
    "auth": False,
    "user": None,
    "tries": 0,
    "cart": [],
    "orders": [],
}.items():
    if k not in st.session_state:
        st.session_state[k] = v


def vnd(n: int) -> str:
    return f"{n:,.0f} d".replace(",", ".")


# --- 1. SECURITY LOGIN ---
if not st.session_state.auth:
    _, c2, _ = st.columns([1, 1.2, 1])
    with c2:
        st.title("🔐 Dang nhap POS")
        if st.session_state.tries >= 5:
            st.error("Khoa tam thoi do sai qua 5 lan. Tai lai trang (F5).")
            st.stop()
        with st.form("login"):
            u = st.text_input("Tai khoan", placeholder="admin hoac staff")
            p = st.text_input("Mat khau", type="password")
            if st.form_submit_button("Dang nhap", type="primary", use_container_width=True):
                acc = USERS.get(u.strip().lower())
                if acc and acc["pw"] == hash_pw(p):
                    st.session_state.auth = True
                    st.session_state.user = acc
                    st.session_state.tries = 0
                    st.rerun()
                else:
                    st.session_state.tries += 1
                    st.error(f"Sai thong tin! Con {5 - st.session_state.tries} lan thu.")
        st.caption("Demo: admin / admin123  |  staff / 123456")
    st.stop()

# --- 2. MENU & TOPPINGS ---
MENU = [
    {
        "id": "TS1",
        "name": "Tra Sua Tran Chau Duong Den",
        "cat": "Tra Sua",
        "price": 35000,
        "img": "https://images.unsplash.com/photo-1558857563-b371033873b8?w=500",
    },
    {
        "id": "TS2",
        "name": "Tra Sua O Long Nuong",
        "cat": "Tra Sua",
        "price": 38000,
        "img": "https://images.unsplash.com/photo-1576092768241-dec231879fc3?w=500",
    },
    {
        "id": "TS3",
        "name": "Matcha Latte Kem Cheese",
        "cat": "Tra Sua",
        "price": 45000,
        "img": "https://images.unsplash.com/photo-1515823064-d6e0c04616a7?w=500",
    },
    {
        "id": "TT1",
        "name": "Tra Dao Cam Sa",
        "cat": "Tra Trai Cay",
        "price": 39000,
        "img": "https://images.unsplash.com/photo-1556679343-c7306c1976bc?w=500",
    },
    {
        "id": "TT2",
        "name": "Tra Vai Hoa Hong",
        "cat": "Tra Trai Cay",
        "price": 42000,
        "img": "https://images.unsplash.com/photo-1499638673689-79a0b5115d87?w=500",
    },
    {
        "id": "DX1",
        "name": "Socola Da Xay Kem Tuoi",
        "cat": "Da Xay",
        "price": 48000,
        "img": "https://images.unsplash.com/photo-1572490122747-3968b75cc699?w=500",
    },
]

TOPPINGS = {
    "Tran chau den": 5000,
    "Tran chau trang 3Q": 6000,
    "Kem cheese": 10000,
    "Thach dua": 5000,
    "Pudding trung": 7000,
    "Khuc bach": 8000,
}

SIZES = {"Size M": 0, "Size L (+6k)": 6000}
PROMOS = {"TRASUA10": ("percent", 10), "KHACHQUEN": ("fixed", 15000)}


@st.dialog("Tuy chinh mon")
def open_modal(item: dict):
    c1, c2 = st.columns([1, 1.3])
    c1.image(item["img"], use_container_width=True)
    c2.subheader(item["name"])
    c2.write(f"Gia goc: **{vnd(item['price'])}**")

    size = st.radio("Chon Size", list(SIZES.keys()), horizontal=True)
    col_s, col_i = st.columns(2)
    sugar = col_s.selectbox("Muc duong", ["100%", "70%", "50%", "30%", "0%"])
    ice = col_i.selectbox("Muc da", ["100%", "70%", "50%", "30%", "Khong da"])

    st.write("**Chon Topping:**")
    chosen_tops = []
    t_cols = st.columns(2)
    for idx, (t_name, t_price) in enumerate(TOPPINGS.items()):
        if t_cols[idx % 2].checkbox(f"{t_name} (+{t_price // 1000}k)", key=f"t_{item['id']}_{idx}"):
            chosen_tops.append((t_name, t_price))

    qty = st.number_input("So luong", min_value=1, max_value=50, value=1)
    note = st.text_input("Ghi chu", placeholder="It ngot, da rieng...")

    unit = item["price"] + SIZES[size] + sum(p for _, p in chosen_tops)
    total = unit * qty
    st.info(f"Tam tinh: **{vnd(total)}**")

    if st.button("Them vao bill", type="primary", use_container_width=True):
        st.session_state.cart.append(
            {
                "name": item["name"],
                "size": size,
                "sugar": sugar,
                "ice": ice,
                "tops": [t[0] for t in chosen_tops],
                "note": note.strip(),
                "qty": qty,
                "total": total,
            }
        )
        st.rerun()


# --- 3. SIDEBAR ---
with st.sidebar:
    u = st.session_state.user
    st.subheader(f"👤 {u['name']}")
    st.caption(f"Quyen: {u['role'].upper()}")
    if u["role"] == "admin":
        page = st.radio("Menu", ["Quay Tinh Bill", "Bao cao Doanh thu"])
    else:
        page = "Quay Tinh Bill"
    st.divider()
    if st.button("🔒 Dang xuat", use_container_width=True):
        st.session_state.auth = False
        st.session_state.user = None
        st.rerun()


# --- 4. QUAY TINH BILL ---
if page == "Quay Tinh Bill":
    st.title("🧋 POS Tinh Bill Tra Sua")
    col_menu, col_bill = st.columns([1.4, 1], gap="large")

    with col_menu:
        f1, f2 = st.columns([1.5, 1])
        kw = f1.text_input("Tim mon", placeholder="Nhap ten mon...")
        cats = ["Tat ca"] + sorted({m["cat"] for m in MENU})
        cat = f2.selectbox("Danh muc", cats)

        items = [
            m for m in MENU
            if (cat == "Tat ca" or m["cat"] == cat) and kw.lower() in m["name"].lower()
        ]
        cols = st.columns(3)
        for i, m in enumerate(items):
            with cols[i % 3]:
                with st.container(border=True):
                    st.image(m["img"], use_container_width=True)
                    st.markdown(f"**{m['name']}**")
                    st.caption(f"{m['cat']} | {vnd(m['price'])}")
                    if st.button("Chon", key=f"b_{m['id']}", use_container_width=True):
                        open_modal(m)

    with col_bill:
        with st.container(border=True):
            st.subheader("🧾 Hoa don")
            mode = st.radio("Hinh thuc", ["Tai quan", "Mang ve", "App"], horizontal=True)
            info = st.text_input("Ban / Khach / Ma don", value="Ban 01")
            st.divider()

            if not st.session_state.cart:
                st.info("Chua co mon nao trong hoa don.")
            else:
                for idx, c in enumerate(st.session_state.cart):
                    r1, r2 = st.columns([4, 1])
                    top_txt = ", ".join(c["tops"]) if c["tops"] else "Khong topping"
                    r1.markdown(f"**{c['qty']}x {c['name']}** ({c['size
