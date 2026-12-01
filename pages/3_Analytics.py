import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from style import banner
from utils import detect_anomalies, forecast_monthly, get_expenses, require_login

st.set_page_config(page_title="Analytics", page_icon="🤖", layout="wide")
require_login()
user = st.session_state.user

banner("🤖 Analytics", "Forecasts, anomalies and smart insights")
df = get_expenses(user)
if len(df) < 5:
    st.info("Add at least 5 expenses (or load sample data from the Expenses page).")
    st.stop()

t1, t2, t3 = st.tabs(["📈 Forecast", "🚨 Anomalies", "💡 Insights"])

with t1:
    hist, fut = forecast_monthly(df)
    if fut is None:
        st.info("Need at least 2 months of data for forecasting.")
    else:
        fig = go.Figure()
        fig.add_scatter(x=hist.date, y=hist.amount, mode="lines+markers", name="Actual")
        fig.add_scatter(x=fut.date, y=fut.amount, mode="lines+markers", name="Forecast",
                        line=dict(dash="dash"))
        fig.update_layout(title="Monthly spending forecast (Linear Regression)", yaxis_title="₹")
        st.plotly_chart(fig)
        st.metric("Predicted next month", f"₹{fut.amount.iloc[0]:,.0f}")
        st.caption("The current month is partial, so the trend may look lower than reality.")

with t2:
    a = detect_anomalies(df)
    a["status"] = a.anomaly.map({True: "Anomaly", False: "Normal"})
    fig = px.scatter(a, x="date", y="amount", color="status",
                     color_discrete_map={"Anomaly": "red", "Normal": "steelblue"},
                     hover_data=["description", "category"], title="Unusual transactions (Isolation Forest)")
    st.plotly_chart(fig)
    out = a[a.anomaly][["date", "description", "category", "amount"]]
    if out.empty:
        st.success("No unusual transactions detected.")
    else:
        st.warning(f"{len(out)} unusual transaction(s) found:")
        st.dataframe(out, hide_index=True)

with t3:
    now = pd.Timestamp.today()
    last = now.replace(day=1) - pd.Timedelta(days=1)
    cur = df[(df.date.dt.year == now.year) & (df.date.dt.month == now.month)]
    prev = df[(df.date.dt.year == last.year) & (df.date.dt.month == last.month)]
    cs, ps = cur.groupby("category").amount.sum(), prev.groupby("category").amount.sum()

    notes = []
    for cat in cs.index:
        if ps.get(cat, 0) > 0:
            ch = (cs[cat] - ps[cat]) / ps[cat]
            if abs(ch) >= 0.2:
                notes.append(f"{'📈' if ch > 0 else '📉'} You spent **{abs(ch):.0%} {'more' if ch > 0 else 'less'}** "
                             f"on **{cat}** than last month.")
    top = df.groupby("category").amount.sum()
    notes.append(f"🏆 **{top.idxmax()}** is your biggest category overall ({top.max() / top.sum():.0%} of spending).")
    wd = df.groupby(df.date.dt.day_name()).amount.sum()
    notes.append(f"📅 You spend the most on **{wd.idxmax()}s**.")
    days = max((df.date.max() - df.date.min()).days, 1)
    notes.append(f"💸 Average daily spend: **₹{df.amount.sum() / days:,.0f}**.")
    big = df.loc[df.amount.idxmax()]
    notes.append(f"🔎 Biggest single expense: **₹{big.amount:,.0f}** on *{big.description}*.")
    for n in notes:
        st.markdown(n)
    st.download_button("⬇️ Download full report (CSV)", df.to_csv(index=False), "report.csv", "text/csv")
