from datetime import date

import streamlit as st
from style import banner
from utils import (CATEGORIES, add_expense, admin_stats, delete_expense, get_expenses, is_admin,
                   load_sample, predict_category, require_login)

st.set_page_config(page_title="Expenses", page_icon="🧾", layout="wide")
require_login()
user = st.session_state.user

banner("🧾 Expenses", "Add, filter and manage your transactions")


def _predict():
    if st.session_state.desc.strip():
        st.session_state.cat_sel = predict_category(st.session_state.desc)


def _add():
    desc, amt = st.session_state.desc.strip(), st.session_state.amt
    if not desc or amt <= 0:
        st.session_state.flash = ("error", "Enter a description and an amount greater than 0.")
        return
    add_expense(user, st.session_state.dt, desc, st.session_state.cat_sel, amt)
    st.session_state.flash = ("success", f"Added: {desc} (₹{amt:,.0f}) under {st.session_state.cat_sel}")
    st.session_state.desc, st.session_state.amt = "", 0.0


a, b, c, d = st.columns([3, 1.5, 1.5, 1.5])
a.text_input("Description (press Enter to auto-detect category 🤖)", key="desc", on_change=_predict)
b.number_input("Amount (₹)", min_value=0.0, step=50.0, key="amt")
c.selectbox("Category", CATEGORIES, key="cat_sel")
d.date_input("Date", date.today(), key="dt")
st.button("➕ Add expense", on_click=_add)

if "flash" in st.session_state:
    kind, msg = st.session_state.pop("flash")
    (st.success if kind == "success" else st.error)(msg)

st.divider()
df = get_expenses(user)

if df.empty:
    if is_admin():
        if st.button("Load sample data (admin only)"):
            load_sample(user)
            st.rerun()
    else:
        st.info("No expenses yet. Add your first expense above 👆")
else:
    f1, f2 = st.columns([2, 1])
    cats = f1.multiselect("Filter by category", CATEGORIES)
    view = df[df.category.isin(cats)] if cats else df
    st.dataframe(view, hide_index=True)
    st.download_button("⬇️ Download CSV", view.to_csv(index=False), "expenses.csv", "text/csv")
    with st.expander("Delete an expense"):
        del_id = st.number_input("Expense ID", min_value=1, step=1)
        if st.button("Delete"):
            delete_expense(user, del_id)
            st.rerun()

if is_admin():
    with st.expander("🛡️ Admin panel"):
        users, exp = admin_stats()
        st.metric("Registered users", users)
        st.metric("Total expenses stored", exp)
