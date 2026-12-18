import hashlib
import hmac
import os
import secrets
import sqlite3
from datetime import date, datetime
from pathlib import Path

import pandas as pd
import streamlit as st


BASE_DIR = Path(__file__).resolve().parent
DB_PATH = Path(__import__("os").environ.get("IKHLAS_DB_PATH", BASE_DIR / "amlak.db"))


def db():
    return sqlite3.connect(DB_PATH)


def password_hash(value: str, salt: str | None = None) -> str:
    salt = salt or secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac(
        "sha256", value.encode("utf-8"), bytes.fromhex(salt), 310_000
    ).hex()
    return f"{salt}:{digest}"


def verify_password(value: str, stored_hash: str) -> bool:
    try:
        salt, expected = stored_hash.split(":", 1)
    except ValueError:
        return False
    actual = password_hash(value, salt).split(":", 1)[1]
    return hmac.compare_digest(actual, expected)


def init_db():
    with db() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL DEFAULT 'کارمند'
            );

            CREATE TABLE IF NOT EXISTS properties (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                code TEXT UNIQUE,
                title TEXT NOT NULL,
                property_type TEXT NOT NULL,
                location TEXT NOT NULL,
                address TEXT,
                owner_name TEXT,
                rooms INTEGER DEFAULT 0,
                bathrooms INTEGER DEFAULT 0,
                area_m2 REAL DEFAULT 0,
                status TEXT DEFAULT 'فعال',
                notes TEXT,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS customers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                code TEXT UNIQUE,
                name TEXT NOT NULL,
                father_name TEXT,
                phone TEXT,
                address TEXT,
                customer_type TEXT DEFAULT 'متقاضی',
                notes TEXT,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS deals (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                code TEXT UNIQUE,
                deal_type TEXT NOT NULL,
                property_id INTEGER NOT NULL,
                customer_id INTEGER NOT NULL,
                amount REAL DEFAULT 0,
                currency TEXT DEFAULT 'افغانی',
                status TEXT DEFAULT 'جدید',
                description TEXT,
                created_at TEXT NOT NULL,
                FOREIGN KEY(property_id) REFERENCES properties(id),
                FOREIGN KEY(customer_id) REFERENCES customers(id)
            );

            CREATE TABLE IF NOT EXISTS payments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                deal_id INTEGER NOT NULL,
                payment_type TEXT NOT NULL,
                amount REAL NOT NULL,
                currency TEXT NOT NULL,
                payment_date TEXT NOT NULL,
                note TEXT,
                created_at TEXT NOT NULL,
                FOREIGN KEY(deal_id) REFERENCES deals(id)
            );
            """
        )

        if conn.execute("SELECT COUNT(*) FROM properties").fetchone()[0] == 0:
            properties = [
                ("P-023", "آپارتمان زیا پلازا", "آپارتمان", "خیرخانه", "خیرخانه، زیا پلازا، منزل سوم", "احمد شاه احمدی", 3, 2, 118, "فعال"),
                ("P-031", "حویلی کارته چهار", "خانه", "کارته چهار", "کارته چهار، پلاک ۳۱", "محمد یوسف", 5, 4, 280, "فعال"),
                ("P-044", "دکان شهر نو", "دکان", "شهر نو", "شهر نو، همکف", "نادر احمدی", 0, 1, 42, "فعال"),
            ]
            conn.executemany(
                """
                INSERT INTO properties(code, title, property_type, location, address, owner_name,
                                       rooms, bathrooms, area_m2, status, notes, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, '', ?)
                """,
                [(*p, datetime.now().strftime("%Y-%m-%d")) for p in properties],
            )

        if conn.execute("SELECT COUNT(*) FROM customers").fetchone()[0] == 0:
            customers = [
                ("C-014", "احمد شاه احمدی", "عبدالله", "0700123401", "خیرخانه", "مالک"),
                ("C-015", "فریبا نوری", "محمد", "0788112233", "کارته چهار", "کرایه‌گیر"),
                ("C-016", "محمد یوسف", "یوسف", "0799001122", "شهر نو", "خریدار"),
            ]
            conn.executemany(
                """
                INSERT INTO customers(code, name, father_name, phone, address,
                                      customer_type, notes, created_at)
                VALUES (?, ?, ?, ?, ?, ?, '', ?)
                """,
                [(*c, datetime.now().strftime("%Y-%m-%d")) for c in customers],
            )

        if conn.execute("SELECT COUNT(*) FROM deals").fetchone()[0] == 0:
            first_property = conn.execute("SELECT id FROM properties ORDER BY id LIMIT 1").fetchone()[0]
            first_customer = conn.execute("SELECT id FROM customers ORDER BY id LIMIT 1").fetchone()[0]
            conn.execute(
                """
                INSERT INTO deals(code, deal_type, property_id, customer_id, amount, currency,
                                  status, description, created_at)
                VALUES (?, 'کرایه', ?, ?, 9000, 'افغانی', 'بررسی اسناد',
                        'کرایه آپارتمان زیا پلازا', ?)
                """,
                ("IK-1404-018", first_property, first_customer, datetime.now().strftime("%Y-%m-%d")),
            )


st.set_page_config(
    page_title="رهنمای معاملات اخلاص",
    page_icon="🏠",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Vazirmatn:wght@400;500;600;700&display=swap');
    html, body, [class*="css"] { font-family: Vazirmatn, Tahoma, sans-serif; direction: rtl; }
    .stApp { background: #f3efe6; }
    [data-testid="stSidebar"] { background: #fffdf9; border-left: 1px solid #e3d9cb; }
    [data-testid="stHeader"] { background: rgba(243,239,230,.95); }
    .block-container { direction: rtl; max-width: 1180px; }
    h1, h2, h3, p, label, button, input, textarea, select { font-family: Vazirmatn, Tahoma, sans-serif !important; }
    [data-testid="stMetric"] {
        background: #fffdf9; border: 1px solid #e3d9cb; border-radius: 12px;
        padding: 14px; box-shadow: 0 4px 18px rgba(28,25,20,.04);
    }
    .stButton > button, .stDownloadButton > button {
        min-height: 44px; border-radius: 10px; border: 1px solid #d7cbbb;
    }
    .stButton > button[kind="primary"] {
        background: #8a5720; color: #fffdf9; border-color: #8a5720;
    }
    [data-testid="stDataFrame"] { direction: rtl; }
    </style>
    """,
    unsafe_allow_html=True,
)

init_db()

if "authenticated" not in st.session_state:
    st.session_state.authenticated = False
if "user_name" not in st.session_state:
    st.session_state.user_name = ""
if "user_role" not in st.session_state:
    st.session_state.user_role = ""


def login_view():
    with db() as conn:
        has_users = conn.execute("SELECT EXISTS(SELECT 1 FROM users)").fetchone()[0]

    left, center, right = st.columns([1, 1.25, 1])
    with center:
        st.markdown("<br><br>", unsafe_allow_html=True)
        heading = "ورود به دفتر" if has_users else "ساخت حساب مدیر"
        intro = (
            "کاربرد داخل دفتر — سایت و اطلاعات املاک کابل"
            if has_users
            else "این حساب نخستین مدیر سامانه خواهد بود."
        )
        st.markdown(
            f"""
            <div style="text-align:center; background:#fffdf9; border:1px solid #e3d9cb;
                        border-radius:16px; padding:28px 24px; box-shadow:0 8px 24px rgba(28,25,20,.06)">
                <div style="color:#8a5720;font-size:12px;font-weight:700">رهنمای معاملات اخلاص</div>
                <h2 style="margin:8px 0">{heading}</h2>
                <div style="color:#6d665c;font-size:13px">{intro}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        with st.form("login"):
            full_name = st.text_input("نام مدیر") if not has_users else None
            username = st.text_input("نام کاربری")
            password = st.text_input("رمز عبور", type="password")
            confirm = (
                st.text_input("تکرار رمز عبور", type="password")
                if not has_users
                else None
            )
            button_text = "ایجاد حساب مدیر" if not has_users else "ورود"
            submitted = st.form_submit_button(
                button_text, type="primary", use_container_width=True
            )
        if submitted:
            if not has_users:
                if not full_name or not username.strip():
                    st.error("نام مدیر و نام کاربری الزامی هستند.")
                elif len(password) < 12:
                    st.error("رمز عبور باید دست‌کم ۱۲ نویسه داشته باشد.")
                elif password != confirm:
                    st.error("رمز عبور و تکرار آن یکسان نیستند.")
                else:
                    with db() as conn:
                        conn.execute(
                            """
                            INSERT INTO users(name, username, password_hash, role)
                            VALUES (?, ?, ?, ?)
                            """,
                            (
                                full_name.strip(),
                                username.strip(),
                                password_hash(password),
                                "مدیر",
                            ),
                        )
                    st.session_state.authenticated = True
                    st.session_state.user_name = full_name.strip()
                    st.session_state.user_role = "مدیر"
                    st.rerun()
            else:
                with db() as conn:
                    user = conn.execute(
                        "SELECT name, role, password_hash FROM users WHERE username = ?",
                        (username.strip(),),
                    ).fetchone()
                if user and verify_password(password, user[2]):
                    st.session_state.authenticated = True
                    st.session_state.user_name = user[0]
                    st.session_state.user_role = user[1]
                    st.rerun()
                else:
                    st.error("نام کاربری یا رمز عبور اشتباه است.")


if not st.session_state.authenticated:
    login_view()
    st.stop()


with db() as conn:
    property_count = conn.execute("SELECT COUNT(*) FROM properties").fetchone()[0]
    customer_count = conn.execute("SELECT COUNT(*) FROM customers").fetchone()[0]
    open_deals = conn.execute(
        "SELECT COUNT(*) FROM deals WHERE status NOT IN ('تکمیل', 'لغو')"
    ).fetchone()[0]
    collected = conn.execute(
        "SELECT COALESCE(SUM(amount), 0) FROM payments"
    ).fetchone()[0]


st.sidebar.markdown("## رهنمای معاملات اخلاص")
st.sidebar.caption("دفتر معاملات — کابل")
st.sidebar.markdown(f"**{st.session_state.user_name}**  \nنقش: {st.session_state.user_role}")
page = st.sidebar.radio(
    "منو",
    ["داشبورد", "املاک", "مشتریان", "معاملات", "گزارش‌ها"],
    label_visibility="collapsed",
)
st.sidebar.divider()
if st.sidebar.button("خروج"):
    st.session_state.authenticated = False
    st.session_state.user_name = ""
    st.rerun()


if page == "داشبورد":
    st.title("داشبورد")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("املاک", property_count)
    c2.metric("مشتریان", customer_count)
    c3.metric("معاملات باز", open_deals)
    c4.metric("دریافتی ثبت‌شده", f"{collected:,.0f}")

    st.subheader("معاملات اخیر")
    with db() as conn:
        deals_df = pd.read_sql_query(
            """
            SELECT d.code AS کد, d.deal_type AS نوع, p.title AS ملک,
                   c.name AS مشتری, d.amount AS مبلغ, d.currency AS واحد,
                   d.status AS وضعیت, d.created_at AS تاریخ
            FROM deals d
            JOIN properties p ON p.id = d.property_id
            JOIN customers c ON c.id = d.customer_id
            ORDER BY d.id DESC
            LIMIT 10
            """,
            conn,
        )
    st.dataframe(deals_df, use_container_width=True, hide_index=True)


elif page == "املاک":
    st.title("املاک")

    with st.expander("➕ ثبت ملک جدید", expanded=False):
        with st.form("property_form", clear_on_submit=True):
            f1, f2 = st.columns(2)
            with f1:
                title = st.text_input("عنوان ملک")
                property_type = st.selectbox("نوع ملک", ["آپارتمان", "خانه", "دکان", "زمین", "تجارتی"])
                location = st.text_input("ناحیه")
                address = st.text_input("آدرس دقیق")
                owner_name = st.text_input("مالک")
            with f2:
                rooms = st.number_input("تعداد اتاق", 0, 100, 3)
                bathrooms = st.number_input("تعداد تشناب", 0, 100, 2)
                area = st.number_input("مساحت متر مربع", 0.0, 100000.0, 100.0)
                status = st.selectbox("وضعیت", ["فعال", "قفل", "فروخته‌شده", "کرایه‌شده"])
                notes = st.text_area("توضیحات")
            submitted = st.form_submit_button("ذخیره ملک", type="primary")

        if submitted:
            if not title or not location:
                st.error("عنوان و ناحیه الزامی هستند.")
            else:
                with db() as conn:
                    count = conn.execute("SELECT COUNT(*) FROM properties").fetchone()[0]
                    code = f"P-{count + 100}"
                    conn.execute(
                        """
                        INSERT INTO properties(code, title, property_type, location, address,
                                               owner_name, rooms, bathrooms, area_m2,
                                               status, notes, created_at)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """,
                        (code, title, property_type, location, address, owner_name,
                         rooms, bathrooms, area, status, notes, date.today().isoformat()),
                    )
                st.success(f"ملک {code} ثبت شد.")

    with db() as conn:
        properties_df = pd.read_sql_query(
            """
            SELECT code AS کد, title AS عنوان, property_type AS نوع, location AS ناحیه,
                   address AS آدرس, owner_name AS مالک, rooms AS اتاق,
                   bathrooms AS تشناب, area_m2 AS مساحت, status AS وضعیت
            FROM properties ORDER BY id DESC
            """,
            conn,
        )
    search = st.text_input("جستجوی ملک")
    if search:
        mask = properties_df.astype(str).apply(
            lambda column: column.str.contains(search, case=False, na=False)
        ).any(axis=1)
        properties_df = properties_df[mask]
    st.dataframe(properties_df, use_container_width=True, hide_index=True)


elif page == "مشتریان":
    st.title("مشتریان")

    with st.expander("➕ ثبت مشتری یا متقاضی", expanded=False):
        with st.form("customer_form", clear_on_submit=True):
            c1, c2 = st.columns(2)
            with c1:
                name = st.text_input("نام و تخلص")
                father_name = st.text_input("نام پدر")
                phone = st.text_input("شماره تماس")
            with c2:
                address = st.text_input("آدرس")
                customer_type = st.selectbox(
                    "نوع", ["متقاضی", "مالک", "خریدار", "کرایه‌گیر", "شرکت ساختمانی"]
                )
                notes = st.text_area("یادداشت")
            submitted = st.form_submit_button("ذخیره مشتری", type="primary")

        if submitted:
            if not name:
                st.error("نام مشتری الزامی است.")
            else:
                with db() as conn:
                    count = conn.execute("SELECT COUNT(*) FROM customers").fetchone()[0]
                    code = f"C-{count + 100}"
                    conn.execute(
                        """
                        INSERT INTO customers(code, name, father_name, phone, address,
                                              customer_type, notes, created_at)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                        """,
                        (code, name, father_name, phone, address, customer_type,
                         notes, date.today().isoformat()),
                    )
                st.success(f"مشتری {code} ثبت شد.")

    with db() as conn:
        customers_df = pd.read_sql_query(
            """
            SELECT code AS کد, name AS نام, father_name AS نام_پدر, phone AS تماس,
                   address AS آدرس, customer_type AS نوع, created_at AS تاریخ
            FROM customers ORDER BY id DESC
            """,
            conn,
        )
    search = st.text_input("جستجوی مشتری")
    if search:
        mask = customers_df.astype(str).apply(
            lambda column: column.str.contains(search, case=False, na=False)
        ).any(axis=1)
        customers_df = customers_df[mask]
    st.dataframe(customers_df, use_container_width=True, hide_index=True)


elif page == "معاملات":
    st.title("معاملات")

    with db() as conn:
        properties = conn.execute(
            "SELECT id, code, title FROM properties WHERE status = 'فعال' ORDER BY title"
        ).fetchall()
        customers = conn.execute(
            "SELECT id, code, name FROM customers ORDER BY name"
        ).fetchall()

    with st.expander("➕ ثبت معامله جدید", expanded=False):
        if not properties or not customers:
            st.warning("ابتدا یک ملک و یک مشتری ثبت کنید.")
        else:
            with st.form("deal_form", clear_on_submit=True):
                c1, c2 = st.columns(2)
                with c1:
                    deal_type = st.selectbox("نوع معامله", ["کرایه", "فروش", "خرید", "گرو"])
                    property_choice = st.selectbox(
                        "ملک",
                        properties,
                        format_func=lambda p: f"{p[1]} — {p[2]}",
                    )
                    customer_choice = st.selectbox(
                        "طرف معامله",
                        customers,
                        format_func=lambda c: f"{c[1]} — {c[2]}",
                    )
                with c2:
                    amount = st.number_input("مبلغ", 0.0, 100000000.0, 0.0)
                    currency = st.selectbox("واحد پول", ["افغانی", "دالر"])
                    status = st.selectbox(
                        "وضعیت",
                        ["جدید", "بررسی اسناد", "آماده قرارداد", "منتظر امضا", "فعال", "تکمیل", "لغو"],
                    )
                    description = st.text_area("توضیحات")
                submitted = st.form_submit_button("ثبت معامله", type="primary")

            if submitted:
                with db() as conn:
                    count = conn.execute("SELECT COUNT(*) FROM deals").fetchone()[0]
                    code = f"IK-1404-{count + 21}"
                    conn.execute(
                        """
                        INSERT INTO deals(code, deal_type, property_id, customer_id, amount,
                                          currency, status, description, created_at)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """,
                        (code, deal_type, property_choice[0], customer_choice[0],
                         amount, currency, status, description, date.today().isoformat()),
                    )
                st.success(f"معامله {code} ثبت شد.")

    with db() as conn:
        deals_df = pd.read_sql_query(
            """
            SELECT d.id AS شناسه, d.code AS کد, d.deal_type AS نوع, p.title AS ملک,
                   c.name AS طرف, d.amount AS مبلغ, d.currency AS واحد,
                   d.status AS وضعیت, d.description AS توضیحات
            FROM deals d
            JOIN properties p ON p.id = d.property_id
            JOIN customers c ON c.id = d.customer_id
            ORDER BY d.id DESC
            """,
            conn,
        )
    st.dataframe(deals_df, use_container_width=True, hide_index=True)

    if not deals_df.empty:
        selected_id = st.selectbox(
            "انتخاب معامله برای پرداخت",
            deals_df["شناسه"].tolist(),
            format_func=lambda deal_id: deals_df.loc[
                deals_df["شناسه"] == deal_id, "کد"
            ].iloc[0],
        )
        c1, c2 = st.columns(2)
        with c1:
            payment_type = st.text_input("نوع پرداخت", "نسیه")
            payment_amount = st.number_input("مبلغ پرداخت", 0.0, 100000000.0, 0.0)
        with c2:
            payment_currency = st.selectbox("واحد", ["افغانی", "دالر"], key="pay_currency")
            payment_note = st.text_input("یادداشت")
        if st.button("ثبت پرداخت"):
            if payment_amount <= 0:
                st.error("مبلغ پرداخت باید بیشتر از صفر باشد.")
            else:
                with db() as conn:
                    conn.execute(
                        """
                        INSERT INTO payments(deal_id, payment_type, amount, currency,
                                             payment_date, note, created_at)
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                        """,
                        (selected_id, payment_type, payment_amount, payment_currency,
                         date.today().isoformat(), payment_note, datetime.now().isoformat()),
                    )
                st.success("پرداخت ثبت شد.")


elif page == "گزارش‌ها":
    st.title("گزارش‌ها")

    with db() as conn:
        properties_df = pd.read_sql_query(
            "SELECT * FROM properties ORDER BY id DESC", conn
        )
        customers_df = pd.read_sql_query(
            "SELECT * FROM customers ORDER BY id DESC", conn
        )
        deals_df = pd.read_sql_query(
            "SELECT * FROM deals ORDER BY id DESC", conn
        )
        payments_df = pd.read_sql_query(
            "SELECT * FROM payments ORDER BY id DESC", conn
        )

    c1, c2 = st.columns(2)
    with c1:
        st.download_button(
            "دانلود املاک (CSV)",
            properties_df.to_csv(index=False).encode("utf-8-sig"),
            "ikhlas_properties.csv",
            "text/csv",
        )
        st.download_button(
            "دانلود مشتریان (CSV)",
            customers_df.to_csv(index=False).encode("utf-8-sig"),
            "ikhlas_customers.csv",
            "text/csv",
        )
    with c2:
        st.download_button(
            "دانلود معاملات (CSV)",
            deals_df.to_csv(index=False).encode("utf-8-sig"),
            "ikhlas_deals.csv",
            "text/csv",
        )
        st.download_button(
            "دانلود پرداخت‌ها (CSV)",
            payments_df.to_csv(index=False).encode("utf-8-sig"),
            "ikhlas_payments.csv",
            "text/csv",
        )
