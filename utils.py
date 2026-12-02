import os, hmac, sqlite3, hashlib
from datetime import date, timedelta

import numpy as np
import pandas as pd
import streamlit as st
from style import apply_style
from sklearn.ensemble import IsolationForest
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.pipeline import make_pipeline

DB = "expenses.db"
CATEGORIES = ["Food", "Transport", "Shopping", "Bills", "Entertainment", "Health", "Education", "Other"]


# ---------- Database ----------
def conn():
    return sqlite3.connect(DB)


def init_db():
    with conn() as c:
        c.execute("CREATE TABLE IF NOT EXISTS users(username TEXT PRIMARY KEY, salt BLOB, pwd BLOB)")
        c.execute("""CREATE TABLE IF NOT EXISTS expenses(
            id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT, date TEXT,
            description TEXT, category TEXT, amount REAL)""")
        c.execute("""CREATE TABLE IF NOT EXISTS budgets(
            username TEXT, category TEXT, limit_amt REAL, PRIMARY KEY(username, category))""")


# ---------- Auth ----------
def _hash(pw, salt):
    return hashlib.pbkdf2_hmac("sha256", pw.encode(), salt, 100_000)


def register(username, password):
    username = username.strip()
    if not username or len(password) < 4:
        return False, "Enter a username and a password of at least 4 characters."
    with conn() as c:
        if c.execute("SELECT 1 FROM users WHERE username=?", (username,)).fetchone():
            return False, "Username already taken."
        salt = os.urandom(16)
        c.execute("INSERT INTO users VALUES(?,?,?)", (username, salt, _hash(password, salt)))
    return True, "Account created. Please log in."


def login(username, password):
    with conn() as c:
        row = c.execute("SELECT salt, pwd FROM users WHERE username=?", (username.strip(),)).fetchone()
    return bool(row) and hmac.compare_digest(row[1], _hash(password, row[0]))


def require_login():
    init_db()
    apply_style()
    if "user" not in st.session_state:
        st.warning("Please log in first.")
        if st.button("Go to Login"):
            st.switch_page("app.py")
        st.stop()
    with st.sidebar:
        st.markdown("### 💰 Smart Expense Tracker")
        st.write(f"👤 **{st.session_state.user}**")
        if st.button("Logout"):
            del st.session_state["user"]
            st.switch_page("app.py")


# ---------- Expense data ----------
def get_expenses(user):
    with conn() as c:
        df = pd.read_sql_query(
            "SELECT id, date, description, category, amount FROM expenses WHERE username=? ORDER BY date DESC",
            c, params=(user,))
    df["date"] = pd.to_datetime(df["date"])
    return df


def add_expense(user, d, desc, cat, amt):
    with conn() as c:
        c.execute("INSERT INTO expenses(username,date,description,category,amount) VALUES(?,?,?,?,?)",
                  (user, d.isoformat(), desc, cat, float(amt)))


def delete_expense(user, expense_id):
    with conn() as c:
        c.execute("DELETE FROM expenses WHERE id=? AND username=?", (int(expense_id), user))


def get_budgets(user):
    with conn() as c:
        rows = c.execute("SELECT category, limit_amt FROM budgets WHERE username=?", (user,)).fetchall()
    return dict(rows)


def set_budget(user, cat, limit):
    with conn() as c:
        c.execute("INSERT OR REPLACE INTO budgets VALUES(?,?,?)", (user, cat, float(limit)))


def load_sample(user):
    rng = np.random.default_rng(7)
    items = [("Swiggy dinner", "Food", 150, 600), ("Groceries BigBasket", "Food", 400, 1800),
             ("Zomato lunch", "Food", 120, 450), ("Uber ride", "Transport", 100, 450),
             ("Petrol", "Transport", 500, 1500), ("Metro card recharge", "Transport", 100, 500),
             ("Amazon order", "Shopping", 300, 3000), ("Electricity bill", "Bills", 800, 2000),
             ("Netflix subscription", "Entertainment", 199, 649), ("Movie tickets PVR", "Entertainment", 300, 900),
             ("Pharmacy medicines", "Health", 100, 900), ("Udemy course", "Education", 400, 1500)]
    rows = []
    for _ in range(160):
        desc, cat, lo, hi = items[rng.integers(len(items))]
        d = date.today() - timedelta(days=int(rng.integers(0, 180)))
        rows.append((user, d.isoformat(), desc, cat, round(float(rng.uniform(lo, hi)), 2)))
    rows.append((user, (date.today() - timedelta(days=20)).isoformat(), "Laptop repair", "Other", 18500.0))
    rows.append((user, (date.today() - timedelta(days=45)).isoformat(), "Gift for friend", "Other", 9000.0))
    with conn() as c:
        c.executemany("INSERT INTO expenses(username,date,description,category,amount) VALUES(?,?,?,?,?)", rows)


# ---------- ML: auto-categorization ----------
_TRAIN = {
    "Food": ["swiggy", "zomato", "restaurant dinner", "lunch", "groceries", "bigbasket", "pizza", "burger",
             "cafe coffee", "tea snacks", "biryani", "dominos", "mcdonalds", "milk vegetables", "bakery"],
    "Transport": ["uber", "ola cab", "petrol", "diesel", "metro card", "bus ticket", "auto rickshaw", "fuel",
                  "parking", "train ticket", "rapido", "toll", "flight ticket", "car service"],
    "Shopping": ["amazon", "flipkart", "myntra", "clothes", "shoes", "shirt", "mall", "electronics",
                 "mobile cover", "headphones", "watch", "backpack"],
    "Bills": ["electricity bill", "water bill", "wifi internet", "recharge", "mobile bill", "rent",
              "gas cylinder", "insurance premium", "emi", "dth", "broadband"],
    "Entertainment": ["netflix", "movie ticket", "spotify", "pvr", "gaming", "concert", "amazon prime",
                      "hotstar", "youtube premium", "bowling", "party"],
    "Health": ["pharmacy", "medicines", "doctor", "hospital", "gym membership", "dental", "lab test",
               "protein powder", "vitamins", "clinic"],
    "Education": ["course fee", "udemy", "books", "tuition", "stationery", "exam fee", "coursera",
                  "college fees", "notebook", "printout"],
    "Other": ["gift", "donation", "misc", "charity", "repair", "haircut", "laundry", "courier"],
}


@st.cache_resource
def _categorizer():
    X, y = [], []
    for cat, words in _TRAIN.items():
        X += words
        y += [cat] * len(words)
    model = make_pipeline(TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 4)),
                          LogisticRegression(max_iter=1000))
    return model.fit(X, y)


def predict_category(desc):
    return _categorizer().predict([desc.lower().strip()])[0] if desc.strip() else "Other"


# ---------- ML: forecasting ----------
def forecast_monthly(df, n=3):
    m = df.set_index("date")["amount"].resample("MS").sum().reset_index()
    if len(m) < 2:
        return m, None
    X = np.arange(len(m)).reshape(-1, 1)
    model = LinearRegression().fit(X, m["amount"])
    preds = np.maximum(model.predict(np.arange(len(m), len(m) + n).reshape(-1, 1)), 0)
    dates = pd.date_range(m["date"].iloc[-1] + pd.offsets.MonthBegin(1), periods=n, freq="MS")
    return m, pd.DataFrame({"date": dates, "amount": preds})


# ---------- ML: anomaly detection ----------
def detect_anomalies(df):
    d = df.copy()
    if len(d) < 10:
        d["anomaly"] = False
        return d
    X = pd.DataFrame({"amount": np.log1p(d["amount"]),
                      "cat": d["category"].astype("category").cat.codes})
    d["anomaly"] = IsolationForest(contamination=0.08, random_state=42).fit_predict(X) == -1
    return d

# ---------- Admin ----------
def is_admin():
    try:
        admins = list(st.secrets.get("ADMIN_USERS", []))
    except Exception:
        admins = []
    return st.session_state.get("user") in admins


def admin_stats():
    with conn() as c:
        users = c.execute("SELECT COUNT(*) FROM users").fetchone()[0]
        exp = c.execute("SELECT COUNT(*) FROM expenses").fetchone()[0]
    return users, exp
