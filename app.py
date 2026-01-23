import streamlit as st
import pandas as pd
import os
from datetime import datetime
from PIL import Image

# ---------------- SETTINGS ----------------
st.set_page_config(
    page_title="ICAR–IIHR Research Performance Dashboard",
    layout="wide"
)

SCI_CSV = "Scientist Google Scholar and H-index Data Submission (Responses) - Form responses .csv"
MET_CSV = "scholar_metrics_fetched.csv"
LOGO = "iihr_logo.png"

# ---------------- LOAD DATA ----------------
@st.cache_data
def load_data():
    sci = pd.read_csv(SCI_CSV)
    met = pd.read_csv(MET_CSV)

    sci.columns = sci.columns.str.strip()
    met.columns = met.columns.str.strip()

    df = sci.merge(
        met[
            [
                "Google Scholar Profile Link",
                "Fetched H-index",
                "Fetched Citations",
                "Fetched i10-index",
            ]
        ],
        on="Google Scholar Profile Link",
        how="left",
    )

    for col in ["Fetched H-index", "Fetched Citations", "Fetched i10-index"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    return df


def save_scientists(df):
    df.drop(
        columns=[
            "Fetched H-index",
            "Fetched Citations",
            "Fetched i10-index",
        ],
        errors="ignore",
        inplace=True,
    )
    df.to_csv(SCI_CSV, index=False)
    st.cache_data.clear()


df = load_data()

# ---------------- HEADER ----------------
col1, col2 = st.columns([1, 7])

with col1:
    if os.path.exists(LOGO):
        st.image(LOGO, width=100)

with col2:
    st.markdown(
        """
        <h2>ICAR–IIHR Research Performance Dashboard</h2>
        <p style="color:gray;">
        Google Scholar–based institutional analytics
        </p>
        """,
        unsafe_allow_html=True,
    )

st.divider()

# ---------------- METRICS ----------------
valid_h = df["Fetched H-index"].dropna()
valid_h = valid_h[valid_h > 0]

valid_i10 = df["Fetched i10-index"].dropna()
valid_i10 = valid_i10[valid_i10 > 0]

total_citations = int(df["Fetched Citations"].fillna(0).sum())
avg_h = round(valid_h.mean(), 2)
avg_i10 = round(valid_i10.mean(), 2)

m1, m2, m3 = st.columns(3)
m1.metric("Total Citations", f"{total_citations:,}")
m2.metric("Average h-index", avg_h)
m3.metric("Average i10-index", avg_i10)

st.divider()

# ---------------- SEARCH ----------------
st.subheader("Search Scientist")

search = st.text_input("Enter scientist name")

view_df = df.copy()

if search.strip():
    view_df = view_df[
        view_df["Full Name of Scientist"]
        .astype(str)
        .str.contains(search, case=False, na=False)
    ]

# Alphabetical order
view_df = view_df.sort_values("Full Name of Scientist")

# ---------------- ADD SCIENTIST ----------------
st.subheader("Add Scientist")

with st.form("add_form"):
    name = st.text_input("Full Name")
    designation = st.text_input("Designation")
    station = st.text_input("Station / Division / Section")
    scholar = st.text_input("Google Scholar Profile Link")

    add_btn = st.form_submit_button("Add")

    if add_btn and name and scholar:
        new_row = {
            "Full Name of Scientist": name,
            "Designation": designation,
            "Station / Division / Section": station,
            "Google Scholar Profile Link": scholar,
        }
        df = pd.concat([df, pd.DataFrame([new_row])], ignore_index=True)
        save_scientists(df)
        st.success("Scientist added successfully")

st.divider()

# ---------------- EDIT / DELETE ----------------
st.subheader("Edit / Delete Scientist")

names = sorted(df["Full Name of Scientist"].dropna().unique())
selected = st.selectbox("Select scientist", names)

row = df[df["Full Name of Scientist"] == selected].iloc[0]

with st.form("edit_form"):
    e_name = st.text_input("Full Name", row["Full Name of Scientist"])
    e_des = st.text_input("Designation", row.get("Designation", ""))
    e_sta = st.text_input("Station / Division / Section", row.get("Station / Division / Section", ""))
    e_sch = st.text_input("Scholar Link", row["Google Scholar Profile Link"])

    c1, c2 = st.columns(2)
    update = c1.form_submit_button("Update")
    delete = c2.form_submit_button("Delete")

    if update:
        df.loc[
            df["Full Name of Scientist"] == selected,
            [
                "Full Name of Scientist",
                "Designation",
                "Station / Division / Section",
                "Google Scholar Profile Link",
            ],
        ] = [e_name, e_des, e_sta, e_sch]
        save_scientists(df)
        st.success("Updated successfully")

    if delete:
        df = df[df["Full Name of Scientist"] != selected]
        save_scientists(df)
        st.warning("Scientist deleted")

st.divider()

# ---------------- TABLE ----------------
st.subheader("Scientist Metrics")

display_cols = [
    "Full Name of Scientist",
    "Designation",
    "Station / Division / Section",
    "Fetched H-index",
    "Fetched i10-index",
    "Fetched Citations",
]

display_cols = [c for c in display_cols if c in view_df.columns]

st.dataframe(view_df[display_cols], use_container_width=True)

# ---------------- FOOTER ----------------
last_updated = datetime.fromtimestamp(
    os.path.getmtime(MET_CSV)
).strftime("%d %b %Y, %I:%M %p")

st.caption(f"Last Scholar sync: {last_updated}")
st.caption("Auto-updated weekly via scheduler")