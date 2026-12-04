import streamlit as st
import pandas as pd
from pathlib import Path
from datetime import datetime, timezone
from fractions import Fraction
import uuid

# ==========================================
# MYSTIC RACING INTELLIGENCE
# PROOFING SYSTEM V1
# ==========================================

st.set_page_config(
    page_title="Mystic Racing Intelligence",
    page_icon="🏇",
    layout="wide"
)

DATA_FILE = Path("proofing.csv")

COLUMNS = [
    "ID", "Published", "Date", "Horse",
    "Course", "Race Time", "Original Odds",
    "Result", "SP", "Profit"
]

# ==========================================
# STYLING
# ==========================================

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
    background: #1e303c;
    padding: 16px;
    border-radius: 10px;
}
.stButton button {
    background-color: #176b52;
    color: white;
    border-radius: 7px;
}
</style>
""", unsafe_allow_html=True)


# ==========================================
# DATA MANAGEMENT
# ==========================================

def load_data():
    if DATA_FILE.exists():
        try:
            df = pd.read_csv(DATA_FILE)
            for col in COLUMNS:
                if col not in df.columns:
                    df[col] = ""
            return df[COLUMNS]
        except Exception:
            st.error("Could not read the proofing file.")
    return pd.DataFrame(columns=COLUMNS)


def save_data(df):
    df.to_csv(DATA_FILE, index=False)


def decimal_odds(value):
    value = str(value).strip().lower()

    if value in ["evens", "even", "evs"]:
        return 2.0

    if "/" in value:
        return float(Fraction(value)) + 1

    return float(value)


def calculate_profit(result, odds):
    if result == "Won":
        return round(decimal_odds(odds) - 1, 2)
    elif result == "Lost":
        return -1.0
    elif result == "Non-runner":
        return 0.0
    return None


df = load_data()


# ==========================================
# HEADER
# ==========================================

st.title("🏇 MYSTIC RACING INTELLIGENCE")

st.markdown(
    "**INDEPENDENT RACING SELECTIONS & PERFORMANCE PROOFING**"
)

st.caption(
    "Selections recorded before the race. "
    "Results tracked transparently."
)

st.divider()


# ==========================================
# PERFORMANCE STATISTICS
# ==========================================

total = len(df)

wins = len(df[df["Result"] == "Won"])
losses = len(df[df["Result"] == "Lost"])
non_runners = len(df[df["Result"] == "Non-runner"])

settled = wins + losses

strike_rate = (
    wins / settled * 100 if settled > 0 else 0
)

profit = pd.to_numeric(
    df["Profit"], errors="coerce"
).fillna(0).sum()

a, b, c, d, e = st.columns(5)

a.metric("Selections", total)
b.metric("Winners", wins)
c.metric("Strike Rate", f"{strike_rate:.1f}%")
d.metric("Profit / Loss", f"{profit:+.2f} pts")
e.metric("Non-runners", non_runners)

st.caption("Level stakes: 1 point per selection. Returns calculated to original recorded odds.")

st.divider()


# ==========================================
# TODAY'S SELECTIONS
# ==========================================

st.subheader("🏆 TODAY'S SELECTIONS")

today = datetime.now().date().isoformat()

if total:
    today_df = df[df["Date"].astype(str) == today]
else:
    today_df = df

if len(today_df):
    st.dataframe(
        today_df[
            ["Horse", "Course", "Race Time",
             "Original Odds", "Result", "SP"]
        ],
        use_container_width=True,
        hide_index=True
    )
else:
    st.info("No selections published for today yet.")


# ==========================================
# FULL PROOFING RECORD
# ==========================================

st.subheader("📜 COMPLETE PROOFING HISTORY")

if total:
    display_df = df.copy()
    display_df["Profit"] = pd.to_numeric(
        display_df["Profit"], errors="coerce"
    )

    st.dataframe(
        display_df.sort_values(
            "Published", ascending=False
        )[
            ["Published", "Date", "Horse", "Course",
             "Race Time", "Original Odds",
             "Result", "SP", "Profit"]
        ],
        use_container_width=True,
        hide_index=True
    )
else:
    st.info("Our proofing history will appear here.")

st.divider()


# ==========================================
# ADMIN ACCESS
# ==========================================

st.subheader("🔐 ADMINISTRATION")

admin_password = st.secrets.get("admin_password", "")

if not admin_password:
    st.warning(
        "Admin access needs configuring in Streamlit Cloud "
        "before selections can be entered. "
        "See the setup instructions below."
    )

else:
    entered_password = st.text_input(
        "Admin password",
        type="password"
    )

    if entered_password == admin_password:

        st.success("Admin access granted.")

        # ----------------------------------
        # ADD NEW SELECTION
        # ----------------------------------

        st.subheader("➕ PUBLISH A NEW SELECTION")

        with st.form("new_selection"):

            horse = st.text_input("Horse name")
            course = st.text_input("Racecourse")

            col1, col2 = st.columns(2)

            with col1:
                race_date = st.date_input(
                    "Race date"
                )

            with col2:
                race_time = st.text_input(
                    "Race time (e.g. 14:35)"
                )

            odds = st.text_input(
                "Original selection odds (e.g. 7/2 or 4.5)"
            )

            submitted = st.form_submit_button(
                "PUBLISH SELECTION"
            )

            if submitted:

                try:
                    if not all([
                        horse.strip(),
                        course.strip(),
                        race_time.strip(),
                        odds.strip()
                    ]):
                        st.error("Please complete every field.")

                    else:
                        decimal_odds(odds)

                        duplicate = False

                        if len(df):
                            duplicate = (
                                (df["Horse"].str.lower() == horse.strip().lower()) &
                                (df["Course"].str.lower() == course.strip().lower()) &
                                (df["Date"].astype(str) == race_date.isoformat()) &
                                (df["Race Time"].astype(str) == race_time.strip())
                            ).any()

                        if duplicate:
                            st.error(
                                "This selection is already recorded."
                            )

                        else:
                            new_row = {
                                "ID": str(uuid.uuid4()),
                                "Published": datetime.now(
                                    timezone.utc
                                ).isoformat(timespec="seconds"),
                                "Date": race_date.isoformat(),
                                "Horse": horse.strip(),
                                "Course": course.strip(),
                                "Race Time": race_time.strip(),
                                "Original Odds": odds.strip(),
                                "Result": "Pending",
                                "SP": "",
                                "Profit": ""
                            }

                            df = pd.concat(
                                [df, pd.DataFrame([new_row])],
                                ignore_index=True
                            )

                            save_data(df)

                            st.success(
                                f"{horse} successfully published!"
                            )

                            st.rerun()

                except Exception:
                    st.error(
                        "Invalid odds. Use formats such as 7/2, "
                        "4/1, 5/2 or decimal odds such as 4.5."
                    )

        st.divider()

        # ----------------------------------
        # UPDATE RESULTS
        # ----------------------------------

        st.subheader("🏁 UPDATE RACE RESULTS")

        pending = df[
            df["Result"].astype(str) == "Pending"
        ]

        if len(pending):

            choices = {}

            for _, row in pending.iterrows():
                label = (
                    f"{row['Horse']} | {row['Course']} | "
                    f"{row['Date']} {row['Race Time']}"
                )
                choices[label] = row["ID"]

            selected_label = st.selectbox(
                "Select horse",
                list(choices.keys())
            )

            selected_id = choices[selected_label]

            result = st.selectbox(
                "Race result",
                ["Won", "Lost", "Non-runner"]
            )

            sp = st.text_input(
                "Starting price (optional, e.g. 5/1)"
            )

            if st.button("SAVE RESULT"):

                try:
                    if sp.strip():
                        decimal_odds(sp)

                    index = df.index[
                        df["ID"] == selected_id
                    ][0]

                    df.at[index, "Result"] = result
                    df.at[index, "SP"] = sp.strip()
                    df.at[index, "Profit"] = calculate_profit(
                        result,
                        df.at[index, "Original Odds"]
                    )

                    save_data(df)

                    st.success("Race result saved.")
                    st.rerun()

                except Exception:
                    st.error("Please check the starting price.")

        else:
            st.info("All selections have been settled.")

        st.divider()

        # ----------------------------------
        # BACKUP
        # ----------------------------------

        st.subheader("💾 PROOFING BACKUP")

        st.download_button(
            "DOWNLOAD ALL SELECTIONS (CSV)",
            data=df.to_csv(index=False).encode("utf-8"),
            file_name="mystic_racing_proofing.csv",
            mime="text/csv"
        )

    elif entered_password:
        st.error("Incorrect password.")


# ==========================================
# METHODOLOGY
# ==========================================

st.divider()

st.subheader("ABOUT MYSTIC RACING INTELLIGENCE")

st.write("""
Mystic Racing Intelligence is an independent horse racing
selection and analysis project.

Selections are published before racing and retained in
a permanent proofing history.

Every selection is tracked, including losing selections
and non-runners.

Performance is measured using level stakes of one point.
The original published odds are used to calculate returns.

Our aim is to establish a consistent, transparent and
verifiable selection method.
""")

st.caption(
    "Mystic Racing Intelligence | Racing Intelligence & Proofing"
)
