import streamlit as st
import pandas as pd
from datetime import datetime
from pathlib import Path

st.set_page_config(
    page_title="Mystic Racing Intelligence",
    page_icon="🏇",
    layout="wide"
)

st.markdown("""
<style>
.stApp {
    background-color: #101820;
    color: white;
}
h1, h2, h3, p, label {
    color: white !important;
}
[data-testid="stMetric"] {
    background: #1d2b36;
    padding: 18px;
    border-radius: 10px;
}
thead tr th {
    background-color: #263946 !important;
}
</style>
""", unsafe_allow_html=True)

DATA_FILE = Path("proofing.csv")

st.title("🏇 MYSTIC RACING INTELLIGENCE")
st.caption("INDEPENDENT RACING SELECTIONS & PERFORMANCE PROOFING")

st.divider()

if DATA_FILE.exists():
    df = pd.read_csv(DATA_FILE)
else:
    df = pd.DataFrame(columns=[
        "Date", "Horse", "Course", "Time",
        "Odds", "Result", "Profit"
    ])

st.subheader("📊 PERFORMANCE OVERVIEW")

total = len(df)
wins = len(df[df["Result"] == "Won"]) if total else 0
losses = len(df[df["Result"] == "Lost"]) if total else 0
settled = wins + losses

strike = (wins / settled * 100) if settled else 0
profit = pd.to_numeric(df["Profit"], errors="coerce").fillna(0).sum() if total else 0

a, b, c, d = st.columns(4)

a.metric("Selections", total)
b.metric("Winners", wins)
c.metric("Strike Rate", f"{strike:.1f}%")
d.metric("Profit / Loss", f"{profit:+.2f} pts")

st.divider()

st.subheader("🏆 TODAY'S SELECTIONS")

today = datetime.now().strftime("%Y-%m-%d")
today_df = df[df["Date"].astype(str) == today] if total else df

if len(today_df):
    st.dataframe(today_df, use_container_width=True, hide_index=True)
else:
    st.info("Today's selections will appear here once published.")

st.divider()

st.subheader("📜 FULL PROOFING RECORD")

if total:
    st.dataframe(
        df.sort_values("Date", ascending=False),
        use_container_width=True,
        hide_index=True
    )
else:
    st.info("No selections recorded yet.")

st.divider()

st.subheader("📈 OUR APPROACH")

st.write("""
Mystic Racing Intelligence uses a structured race-analysis
process to identify potential betting selections.

Every selection should be recorded before the race begins.
Winners, losers and non-runners are retained in the record.

Our objective is transparent, consistent and independently
checkable performance tracking.
""")

st.caption("Mystic Racing Intelligence | Selection proofing")
