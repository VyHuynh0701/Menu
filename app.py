import json
import os
import sqlite3
import unicodedata
from datetime import datetime, timedelta, timezone
from hmac import compare_digest
from pathlib import Path
from uuid import uuid4

import streamlit as st

st.set_page_config(page_title="Trà sữa Noel · POS", page_icon="🎄", layout="wide")
VN = timezone(timedelta(hours=7))
DB = Path(__file__).with_name("don_noel.sqlite3")
MENU = [
    ("Trà sữa trân châu đường đen", "Trà sữa", 35000, "#ae7957", "#eedbc9"),
    ("Trà sữa ô long nướng", "Trà sữa", 38000, "#ba8c61", "#f4e3c2"),
    ("Matcha latte kem cheese", "Trà sữa", 45000, "#7e9d63", "#e2ead5"),
    ("Trà đào cam sả", "Trà trái cây", 39000, "#dc9554", "#f8e0b9"),
    ("Trà vải hoa hồng", "Trà trái cây", 42000, "#c58088", "#f4dfe3"),
    ("Sô cô la đá xay kem tươi", "Đá xay", 48000, "#795646", "#e6dbcf"),
]
TOPS = {"Trân châu đen":5000, "Trân châu trắng 3Q":6000, "Kem cheese":10000,
        "Thạch dừa":5000, "Pudding trứng":7000, "Khúc bạch":8000}
ACCOUNTS = {"admin": ("Quản lý", "POS_ADMIN_PASSWORD", "admin123"),
            "staff": ("Thu ngân", "POS_STAFF_PASSWORD", "123456")}
s = st.session_state


def money(value):
    return f"{value:,} ₫".replace(",", ".")


def search_key(value):
    value = value.casefold().replace("đ", "d")
    return "".join(c for c in unicodedata.normalize("NFD", value) if not unicodedata.combining(c))


def connect():
    db = sqlite3.connect(DB, timeout=8)
    db.execute("CREATE TABLE IF NOT EXISTS orders (id TEXT PRIMARY KEY, day TEXT, data TEXT)")
    return db


def receipt(order):
    lines = [f"TRÀ SỮA NOEL · {order['id']}", order['time'],
             f"{order['mode']} · {order['info']}", f"Thu ngân: {order['user']}"]
    for row in order["items"]:
        lines.extend([f"{row['qty']} × {row['name']} · {money(row['total'])}", row["details"]])
    lines.extend([f"Tạm tính: {money(order['subtotal'])}", f"Giảm giá: {money(order['discount'])}",
                  f"Thành tiền: {money(order['total'])}", order['method']])
    if order['method'] == 'Tiền mặt':
        lines.extend([f"Khách đưa: {money(order['paid'])}", f"Tiền thối: {money(order['paid']-order['total'])}"])
    return "\n".join(lines)


st.markdown("""<style>
.stApp {background:#faf8f1;color:#213f36;color-scheme:light}
[data-testid=stSidebar]{background:#e8efe7}
h1,h2,h3{color:#17493b;font-family:Georgia,serif}
.banner{background:radial-gradient(circle at 90% 18%,#dfbf7a 1px,transparent 2px) 0 0/55px 47px,
 linear-gradient(115deg,#103d32,#25634d);border-radius:18px;padding:28px 32px;color:#fff6df;
 border-bottom:5px solid #b39559;margin-bottom:18px}
.banner h1{margin:0;color:#fff6df;font: bold clamp(32px,5vw,54px) Georgia,serif}
.banner small{font-weight:700;letter-spacing:.14em;color:#f2dba5}
.art{height:105px;display:grid;place-items:center;border-radius:12px;overflow:hidden}
.cup{position:relative;width:48px;height:62px;border:3px solid #fff8eb;border-radius:5px 5px 15px 15px;
 display:grid;place-items:center;color:#fff7e7;font-size:22px;box-shadow:5px 5px 0 #0001;transform:rotate(-8deg)}
.cup:before{content:"";position:absolute;width:6px;height:15px;top:-16px;right:8px;background:repeating-linear-gradient(35deg,#a32f3b 0 4px,#fff6df 4px 8px)}
.cup:after{content:"";position:absolute;width:53px;height:6px;top:-4px;background:#fff8ec;border-radius:5px}
button[kind=primary],button[kind=primaryFormSubmit]{background:#992c3a;border-color:#992c3a;color:white}
</style>""", unsafe_allow_html=True)
st.markdown('<div class="banner"><small>❄ &nbsp; QUẦY TRÀ SỮA</small><h1>Trà sữa Noel</h1></div>', unsafe_allow_html=True)

if not s.get("user"):
    _, col, _ = st.columns([1,2,1])
    with col:
        with st.form("login"):
            st.subheader("Đăng nhập vào quầy")
            login = st.text_input("Tài khoản")
            password = st.text_input("Mật khẩu", type="password")
            submit = st.form_submit_button("Đăng nhập", type="primary")
        now = datetime.now().timestamp()
        if s.get("locked", 0) > now:
            st.error("Bạn đã nhập sai 5 lần. Vui lòng thử lại sau một phút.")
        elif submit:
            login = login.strip().lower()
            account = ACCOUNTS.get(login)
            if account and compare_digest(password.encode(), os.getenv(account[1], account[2]).encode()):
                s.user = login
                s.tries = 0
                st.rerun()
            else:
                s.tries = s.get("tries", 0) + 1
                if s.tries >= 5:
                    s.locked = now + 60
                    s.tries = 0
                    st.rerun()
                st.error(f"Sai tài khoản hoặc mật khẩu. Còn {5-s.tries} lần thử.")
        if all(os.getenv(a[1]) is None for a in ACCOUNTS.values()):
            st.caption("Dùng thử · Quản lý: admin / admin123 · Thu ngân: staff / 123456")
    st.stop()

s.setdefault("cart", [])
s.setdefault("bill", uuid4().hex)
with st.sidebar:
    st.header("🎄 Trà sữa Noel")
    st.write(f"{ACCOUNTS[s.user][0]} · {s.user}")
    page = st.radio("Khu vực", ["Quầy bán hàng", "Báo cáo doanh thu"] if s.user == "admin" else ["Quầy bán hàng"])
    if st.button("Đăng xuất"):
        s.clear()
        st.rerun()

if page == "Báo cáo doanh thu" and s.user == "admin":
    st.header(page)
    day = st.date_input("Ngày bán", datetime.now(VN).date())
    with connect() as db:
        orders = [json.loads(x[0]) for x in db.execute("SELECT data FROM orders WHERE day=? ORDER BY rowid DESC", (day.isoformat(),))]
    a,b,c = st.columns(3)
    a.metric("Doanh thu sau giảm", money(sum(o["total"] for o in orders)))
    b.metric("Hóa đơn", len(orders))
    c.metric("Số ly", sum(r["qty"] for o in orders for r in o["items"]))
    for o in orders:
        with st.expander(f"{o['time'][-8:]} · {o['info']} · {money(o['total'])}"):
            st.text(receipt(o))
    if not orders:
        st.info("Chưa có hóa đơn trong ngày này.")
    st.stop()


def close_item():
    s.pop("selected", None)


@st.dialog("Tùy chỉnh món", on_dismiss=close_item)
def customize(item):
    name, _, price, _, _ = item
    st.subheader(name)
    size = st.radio("Kích cỡ", ["M", "L (+6.000 ₫)"], horizontal=True)
    a,b = st.columns(2)
    sugar = a.selectbox("Mức đường", ["100%", "70%", "50%", "30%", "0%"])
    ice = b.selectbox("Mức đá", ["100%", "70%", "50%", "30%", "Không đá"])
    tops = st.multiselect("Topping", TOPS.keys(), format_func=lambda t: f"{t} (+{money(TOPS[t])})")
    qty = st.number_input("Số lượng", 1, 50, 1)
    note = st.text_input("Ghi chú")
    total = qty * (price + (6000 if size.startswith("L") else 0) + sum(TOPS[t] for t in tops))
    if st.button("Thêm vào hóa đơn · " + money(total), type="primary"):
        details = " · ".join(filter(None, [f"Size {size[0]}", f"Đường {sugar}", f"Đá {ice}", ", ".join(tops), note.strip()]))
        s.pop("selected", None)
        s.cart.append(dict(name=name, qty=qty, total=total, details=details))
        st.rerun()


left,right = st.columns([1.5,1],gap="large")
with left:
    st.header("Thực đơn")
    kw = st.text_input("Tìm món", placeholder="Nhập tên món, ví dụ: tra dao")
    cat = st.radio("Danh mục", ["Tất cả","Trà sữa","Trà trái cây","Đá xay"], horizontal=True)
    items = [m for m in MENU if cat in ("Tất cả", m[1]) and search_key(kw.strip()) in search_key(m[0])]
    if not items:
        st.info("Không tìm thấy món phù hợp.")
    for start in range(0,len(items),2):
        for col,item in zip(st.columns(2),items[start:start+2]):
            name, category, price, color, bg = item
            with col.container(border=True):
                st.markdown(f'<div class="art" style="background:{bg}"><div class="cup" style="background:{color}">❄</div></div>',unsafe_allow_html=True)
                st.write(f"**{name}**")
                st.caption(category)
                if st.button(f"Chọn · {money(price)}", key=name, use_container_width=True):
                    s.selected = item

if s.get("selected"):
    customize(s.selected)

with right:
    with st.container(border=True):
        st.header("Hóa đơn")
        if s.get("last"):
            st.success("Đã lưu hóa đơn " + s.last["id"])
            st.download_button("Tải hóa đơn vừa bán", receipt(s.last), s.last["id"]+".txt")
        k = s.bill
        mode = st.radio("Hình thức", ["Tại quán","Mang về","App"], horizontal=True, key=k+"mode")
        info = st.text_input("Bàn / Khách / Mã đơn", key=k+"info", placeholder="Ví dụ: Bàn 01")
        if not s.cart:
            st.info("Chọn món từ thực đơn để bắt đầu.")
            st.stop()
        for i,r in enumerate(s.cart):
            st.divider()
            a,b = st.columns([4,1])
            a.write(f"**{r['qty']} × {r['name']}**")
            a.text(r["details"])
            a.write(money(r["total"]))
            if b.button("Xóa",key=f"del{i}"):
                s.cart.pop(i)
                st.rerun()
        subtotal = sum(r["total"] for r in s.cart)
        promo = st.text_input("Mã giảm giá",key=k+"promo").strip().upper()
        invalid = promo not in ("","TRASUA10","KHACHQUEN")
        if invalid:
            st.error("Mã chưa hợp lệ. Hãy sửa hoặc xóa mã để tiếp tục.")
        discount = subtotal//10 if promo=="TRASUA10" else min(15000,subtotal) if promo=="KHACHQUEN" else 0
        total = subtotal-discount
        st.write(f"Tạm tính: {money(subtotal)} · Giảm: {money(discount)}")
        st.metric("Khách cần trả", money(total))
        method = st.selectbox("Thanh toán", ["Tiền mặt","Chuyển khoản","Thẻ"],key=k+"method")
        paid = total
        if method=="Tiền mặt":
            paid = st.number_input("Tiền khách đưa (₫)",min_value=0,value=total,step=1000,key=k+"paid"+str(total))
            st.write(("Tiền thối: " if paid>=total else "Còn thiếu: ") + money(abs(paid-total)))
        if st.button("Xác nhận đã thu tiền", type="primary",disabled=invalid or paid<total):
            now = datetime.now(VN)
            order = dict(id=k, time=now.strftime("%d/%m/%Y %H:%M:%S"), user=s.user, mode=mode,
                         info=info.strip() or "Khách lẻ",items=list(s.cart), subtotal=subtotal,
                         discount=discount, promo=promo,total=total,method=method,paid=paid)
            try:
                with connect() as db:
                    db.execute("INSERT OR IGNORE INTO orders VALUES (?,?,?)",(k,now.date().isoformat(),json.dumps(order,ensure_ascii=False)))
                    saved = json.loads(db.execute("SELECT data FROM orders WHERE id=?",(k,)).fetchone()[0])
            except sqlite3.Error:
                st.error("Chưa thể lưu hóa đơn. Giỏ hàng vẫn còn, vui lòng thử lại.")
                st.stop()
            s.last = saved
            s.cart = []
            s.bill = uuid4().hex
            st.rerun()
