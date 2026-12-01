import streamlit as st
from style import apply_style, banner
from utils import init_db, login, register

st.set_page_config(page_title="Smart Expense Tracker", page_icon="💰", layout="wide")
init_db()
apply_style()

if "user" in st.session_state:
    st.switch_page("pages/1_Dashboard.py")

left, right = st.columns([1.3, 1], gap="large")

with left:
    banner("Smart Expense Tracker", "AI-powered expense analysis, forecasting and anomaly detection",
           big=True,
           chips=["📊 Live dashboards", "🤖 Auto-categorization", "📈 Spend forecasting",
                  "🚨 Anomaly alerts", "🎯 Budget tracking"])

with right:
    st.write("")
    st.write("")
    st.subheader("Welcome 👋")
    tab_login, tab_reg = st.tabs(["Login", "Register"])

    with tab_login:
        with st.form("login_form"):
            u = st.text_input("Username / ID")
            p = st.text_input("Password", type="password")
            if st.form_submit_button("Login"):
                if login(u, p):
                    st.session_state.user = u.strip()
                    st.switch_page("pages/1_Dashboard.py")
                else:
                    st.error("Invalid username or password.")

    with tab_reg:
        with st.form("register_form"):
            nu = st.text_input("Choose a username / ID")
            np_ = st.text_input("Choose a password", type="password")
            if st.form_submit_button("Create account"):
                ok, msg = register(nu, np_)
                (st.success if ok else st.error)(msg)
