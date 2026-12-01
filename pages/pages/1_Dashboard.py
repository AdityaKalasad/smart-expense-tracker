import pandas as pd
import plotly.express as px
import streamlit as st
from style import banner
from utils import CATEGORIES, get_budgets, get_expenses, require_login, set_budget

st.set_page_config(page_title="Dashboard", page_icon="📊", layout="wide")
require_login()
user = st.session_state.user

banner("📊 Dashboard", "Your spending at a glance")
df = get_expenses(user)
if df.empty:
    st.info("No expenses yet. Go to the Expenses page to add some (or load sample data).")
    st.stop()

now = pd.Timestamp.today()
last = now.replace(day=1) - pd.Timedelta(days=1)
cur = df[(df.date.dt.year == now.year) & (df.date.dt.month == now.month)]
prev = df[(df.date.dt.year == last.year) & (df.date.dt.month == last.month)]

c1, c2, c3, c4 = st.columns(4)
c1.metric("This month", f"₹{cur.amount.sum():,.0f}",
          f"₹{cur.amount.sum() - prev.amount.sum():,.0f} vs last month", delta_color="inverse")
c2.metric("Last month", f"₹{prev.amount.sum():,.0f}")
c3.metric("Top category (this month)", cur.groupby("category").amount.sum().idxmax() if not cur.empty else "—")
c4.metric("Transactions", len(df))

period = st.radio("Period", ["This month", "Last 3 months", "All time"], horizontal=True, index=1)
view = {"This month": cur,
        "Last 3 months": df[df.date >= now - pd.DateOffset(months=3)],
        "All time": df}[period]

left, right = st.columns(2)
with left:
    if view.empty:
        st.info("No data for this period.")
    else:
        by_cat = view.groupby("category", as_index=False).amount.sum()
        st.plotly_chart(px.pie(by_cat, names="category", values="amount", hole=0.45,
                               title="Spending by category"))
with right:
    monthly = df.set_index("date").amount.resample("MS").sum().reset_index()
    monthly["month"] = monthly.date.dt.strftime("%b %Y")
    st.plotly_chart(px.bar(monthly, x="month", y="amount", title="Monthly spending"))

if not view.empty:
    daily = view.groupby("date", as_index=False).amount.sum()
    st.plotly_chart(px.line(daily, x="date", y="amount", markers=True, title="Daily spending trend"))

st.subheader("🎯 Budgets (this month)")
budgets = get_budgets(user)
with st.expander("Set / update budgets"):
    bc, bl = st.columns(2)
    cat = bc.selectbox("Category", CATEGORIES)
    limit = bl.number_input("Monthly limit (₹)", min_value=0.0, step=500.0)
    if st.button("Save budget"):
        set_budget(user, cat, limit)
        st.rerun()

if not budgets:
    st.caption("No budgets set yet.")
spent = cur.groupby("category").amount.sum().to_dict()
for cat, limit in budgets.items():
    s = spent.get(cat, 0.0)
    ratio = s / limit if limit else 0
    st.progress(min(ratio, 1.0), text=f"{cat}: ₹{s:,.0f} / ₹{limit:,.0f} ({ratio:.0%})")
    if ratio >= 1:
        st.error(f"⚠️ {cat} budget exceeded!")
    elif ratio >= 0.8:
        st.warning(f"{cat} is at {ratio:.0%} of its budget.")
